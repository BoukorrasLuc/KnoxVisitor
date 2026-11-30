-- Knox Visitor : pour chacun des 9 endroits du site, le centre, le côté de l'entrée et la piste de terre, selon la
-- taille du site (S, M, L). DONNÉES SEULEMENT. Généré depuis l'étude du site (scratchpad crash_v2/site/routes.lua,
-- analyse_sites.py, lu dans les fichiers de carte du jeu 42.22.2) par gen_site_data.lua.
--   center = centre du site (D est déplacé en M et L : un étang à l'est-sud-est) ; side = côté de l'entrée (N, E, S, W) ;
--   road = points de la piste, du raccord sur la route existante (premier point, déjà sur la chaussée) à l'entrée
--   (dernier point), coordonnées du monde, segments à 0, 45 ou 90 degrés ; free = demi-côté du plus grand carré libre.
-- I en L : piste redressée par l'étude du poste (crash_v2/base/B_base.md § 4, verifie_piste_I.py) : droite jusqu'à
--   v = 48 puis diagonale, pour ne pas traverser le poste d'écoute (77 cases au lieu de 67, aucune case gênante).

KnoxVisitor = KnoxVisitor or {}
KnoxVisitor.Site = KnoxVisitor.Site or {}

KnoxVisitor.Site.ROUTES = {
    A = { free = 37, street = "Inferno Road",
        S = { x = 9904, y = 10672, side = "E", road = { { 9954, 10672 }, { 9918, 10672 } } },
        M = { x = 9904, y = 10672, side = "E", road = { { 9954, 10672 }, { 9923, 10672 } } },
        L = { x = 9904, y = 10672, side = "E", road = { { 9954, 10672 }, { 9930, 10672 } } },
    },
    B = { free = 83, street = "Riverside Road",
        S = { x = 11440, y = 8416, side = "N", road = { { 11440, 8331 }, { 11440, 8402 } } },
        M = { x = 11440, y = 8416, side = "N", road = { { 11440, 8331 }, { 11440, 8397 } } },
        L = { x = 11440, y = 8416, side = "N", road = { { 11440, 8331 }, { 11440, 8390 } } },
    },
    C = { free = 50, street = "Pony Trot Road",
        S = { x = 8656, y = 8992, side = "E", road = { { 8752, 8992 }, { 8670, 8992 } } },
        M = { x = 8656, y = 8992, side = "E", road = { { 8752, 8992 }, { 8675, 8992 } } },
        L = { x = 8656, y = 8992, side = "E", road = { { 8752, 8992 }, { 8682, 8992 } } },
    },
    D = { free = 16, street = "KY-163",
        S = { x = 6832, y = 7360, side = "W", road = { { 6740, 7360 }, { 6818, 7360 } } },
        M = { x = 6830, y = 7358, side = "W", road = { { 6740, 7358 }, { 6811, 7358 } } },
        L = { x = 6821, y = 7360, side = "W", road = { { 6740, 7360 }, { 6795, 7360 } } },
    },
    E = { free = 102, street = "Deer Trail Road",
        S = { x = 6400, y = 11008, side = "W", road = { { 6297, 11008 }, { 6386, 11008 } } },
        M = { x = 6400, y = 11008, side = "W", road = { { 6297, 11008 }, { 6381, 11008 } } },
        L = { x = 6400, y = 11008, side = "W", road = { { 6297, 11008 }, { 6374, 11008 } } },
    },
    F = { free = 58, street = "KY-163",
        S = { x = 4864, y = 5920, side = "E", road = { { 4951, 5920 }, { 4878, 5920 } } },
        M = { x = 4864, y = 5920, side = "E", road = { { 4951, 5920 }, { 4883, 5920 } } },
        L = { x = 4864, y = 5920, side = "E", road = { { 4951, 5920 }, { 4890, 5920 } } },
    },
    G = { free = 88, street = "Echo Creek Road",
        S = { x = 2944, y = 11776, side = "S", road = { { 2944, 11865 }, { 2944, 11790 } } },
        M = { x = 2944, y = 11776, side = "S", road = { { 2944, 11865 }, { 2944, 11795 } } },
        L = { x = 2944, y = 11776, side = "S", road = { { 2944, 11865 }, { 2944, 11802 } } },
    },
    H = { free = 79, street = "KY-79",
        S = { x = 10192, y = 14032, side = "S", road = { { 10192, 14112 }, { 10192, 14046 } } },
        M = { x = 10192, y = 14032, side = "S", road = { { 10192, 14112 }, { 10192, 14051 } } },
        L = { x = 10192, y = 14032, side = "S", road = { { 10192, 14112 }, { 10192, 14058 } } },
    },
    I = { free = 55, street = "",
        S = { x = 7648, y = 10864, side = "N", road = { { 7698, 10803 }, { 7691, 10803 }, { 7648, 10846 }, { 7648, 10850 } } },
        M = { x = 7648, y = 10864, side = "N", road = { { 7698, 10803 }, { 7686, 10803 }, { 7648, 10841 }, { 7648, 10845 } } },
        L = { x = 7648, y = 10864, side = "N", road = { { 7698, 10803 }, { 7661, 10803 }, { 7648, 10816 }, { 7648, 10838 } } },
    },
}
