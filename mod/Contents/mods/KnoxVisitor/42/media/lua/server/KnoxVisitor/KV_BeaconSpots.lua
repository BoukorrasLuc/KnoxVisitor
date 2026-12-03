-- Knox Visitor 0.5.0 : les places possibles du copilote de WHIPPOORWILL 2 (la balise sur 243,0 MHz), pour chacun
-- des 9 endroits du site. FICHIER GÉNÉRÉ par dev/cartes/balise.py (carte vanilla du jeu 42.22.2 : .lotpack,
-- .lotheader, objects.lua ; règles : voir ce script) ; ne pas modifier à la main. Lu par
-- server/KnoxVisitor/KV_BeaconServer.lua (B.candidates) et par dev/test_balise.lua.
--   x, y = centre de la fenêtre de 13 x 13 cases ; d = distance au centre de base de l'endroit (Site.SPOTS) ;
--   a = direction en degrés (0 = est, 90 = sud) ; kind = woods (forêt) ou grass (herbe) ; free = part de sol libre.

KnoxVisitor = KnoxVisitor or {}

KnoxVisitor.BeaconSpots = {
    A = {   -- 268 points possibles sur la carte vanilla
        { x = 10165, y = 10742, d = 270, a = 15, kind = "woods", free = 0.88 },
        { x = 9862, y = 11150, d = 480, a = 95, kind = "woods", free = 0.89 },
        { x = 9536, y = 10981, d = 480, a = 140, kind = "woods", free = 1.00 },
        { x = 9481, y = 10826, d = 450, a = 160, kind = "woods", free = 1.00 },
        { x = 9754, y = 10412, d = 300, a = 240, kind = "woods", free = 1.00 },
        { x = 9857, y = 10406, d = 270, a = 260, kind = "woods", free = 0.98 },
        { x = 9987, y = 10199, d = 480, a = 280, kind = "woods", free = 1.00 },
        { x = 10164, y = 10522, d = 300, a = 330, kind = "woods", free = 1.00 },
    },
    B = {   -- 147 points possibles sur la carte vanilla
        { x = 11883, y = 8494, d = 450, a = 10, kind = "woods", free = 0.92 },
        { x = 11809, y = 8674, d = 450, a = 35, kind = "woods", free = 0.91 },
        { x = 11554, y = 8661, d = 270, a = 65, kind = "woods", free = 0.88 },
        { x = 11096, y = 8175, d = 420, a = 215, kind = "woods", free = 0.97 },
        { x = 11234, y = 8121, d = 360, a = 235, kind = "woods", free = 0.94 },
        { x = 11357, y = 7943, d = 480, a = 260, kind = "woods", free = 0.99 },
        { x = 11523, y = 7943, d = 480, a = 280, kind = "woods", free = 1.00 },
        { x = 11716, y = 8185, d = 360, a = 320, kind = "woods", free = 0.68 },
    },
    C = {   -- 169 points possibles sur la carte vanilla
        { x = 8926, y = 8992, d = 270, a = 0, kind = "grass", free = 1.00 },
        { x = 8897, y = 9336, d = 420, a = 55, kind = "woods", free = 0.96 },
        { x = 8609, y = 9258, d = 270, a = 100, kind = "woods", free = 1.00 },
        { x = 8521, y = 9226, d = 270, a = 120, kind = "woods", free = 0.98 },
        { x = 8357, y = 9243, d = 390, a = 140, kind = "woods", free = 0.99 },
        { x = 8346, y = 9105, d = 330, a = 160, kind = "woods", free = 1.00 },
        { x = 8334, y = 8722, d = 420, a = 220, kind = "woods", free = 0.96 },
        { x = 8995, y = 8653, d = 480, a = 315, kind = "grass", free = 1.00 },
    },
    D = {   -- 299 points possibles sur la carte vanilla
        { x = 7077, y = 7474, d = 270, a = 25, kind = "grass", free = 1.00 },
        { x = 6965, y = 7726, d = 390, a = 70, kind = "grass", free = 1.00 },
        { x = 6591, y = 7704, d = 420, a = 125, kind = "woods", free = 1.00 },
        { x = 6571, y = 7430, d = 270, a = 165, kind = "woods", free = 0.96 },
        { x = 6587, y = 7246, d = 270, a = 205, kind = "woods", free = 1.00 },
        { x = 6705, y = 7088, d = 300, a = 245, kind = "grass", free = 0.91 },
        { x = 6925, y = 7012, d = 360, a = 285, kind = "woods", free = 1.00 },
        { x = 7267, y = 7244, d = 450, a = 345, kind = "woods", free = 0.99 },
    },
    E = {   -- 97 points possibles sur la carte vanilla
        { x = 6695, y = 11060, d = 300, a = 10, kind = "woods", free = 0.92 },
        { x = 6722, y = 11278, d = 420, a = 40, kind = "woods", free = 0.99 },
        { x = 6577, y = 11389, d = 420, a = 65, kind = "woods", free = 0.91 },
        { x = 6426, y = 11307, d = 300, a = 85, kind = "woods", free = 0.91 },
        { x = 6111, y = 10663, d = 450, a = 230, kind = "woods", free = 0.94 },
    },
    F = {   -- 148 points possibles sur la carte vanilla
        { x = 5055, y = 6111, d = 270, a = 45, kind = "woods", free = 0.97 },
        { x = 5029, y = 6273, d = 390, a = 65, kind = "woods", free = 0.96 },
        { x = 4901, y = 6338, d = 420, a = 85, kind = "woods", free = 0.86 },
        { x = 4555, y = 6288, d = 480, a = 130, kind = "woods", free = 0.97 },
        { x = 4421, y = 5998, d = 450, a = 170, kind = "woods", free = 0.93 },
        { x = 4588, y = 5644, d = 390, a = 225, kind = "woods", free = 0.94 },
        { x = 4751, y = 5610, d = 330, a = 250, kind = "woods", free = 0.96 },
        { x = 5140, y = 5689, d = 360, a = 320, kind = "woods", free = 0.98 },
    },
    G = {   -- 297 points possibles sur la carte vanilla
        { x = 3189, y = 11890, d = 270, a = 25, kind = "woods", free = 0.92 },
        { x = 2968, y = 12045, d = 270, a = 85, kind = "woods", free = 0.95 },
        { x = 2655, y = 12121, d = 450, a = 130, kind = "woods", free = 0.96 },
        { x = 2549, y = 11632, d = 420, a = 200, kind = "woods", free = 0.99 },
        { x = 2668, y = 11545, d = 360, a = 220, kind = "woods", free = 0.98 },
        { x = 2719, y = 11386, d = 450, a = 240, kind = "woods", free = 0.99 },
        { x = 3134, y = 11368, d = 450, a = 295, kind = "woods", free = 0.93 },
        { x = 3408, y = 11652, d = 480, a = 345, kind = "grass", free = 1.00 },
    },
    H = {   -- 239 points possibles sur la carte vanilla
        { x = 10487, y = 14084, d = 300, a = 10, kind = "woods", free = 0.99 },
        { x = 10433, y = 14376, d = 420, a = 55, kind = "woods", free = 0.99 },
        { x = 10270, y = 14322, d = 300, a = 75, kind = "woods", free = 0.98 },
        { x = 10168, y = 14301, d = 270, a = 95, kind = "woods", free = 0.98 },
        { x = 9897, y = 14238, d = 360, a = 145, kind = "woods", free = 0.93 },
        { x = 9867, y = 13975, d = 330, a = 190, kind = "woods", free = 0.91 },
        { x = 10037, y = 13811, d = 270, a = 235, kind = "woods", free = 0.96 },
        { x = 10413, y = 13877, d = 270, a = 325, kind = "woods", free = 0.95 },
    },
    I = {   -- 128 points possibles sur la carte vanilla
        { x = 7803, y = 11085, d = 270, a = 55, kind = "woods", free = 0.95 },
        { x = 7648, y = 11284, d = 420, a = 90, kind = "woods", free = 0.88 },
        { x = 7484, y = 11315, d = 480, a = 110, kind = "woods", free = 0.89 },
        { x = 7427, y = 10709, d = 270, a = 215, kind = "grass", free = 1.00 },
        { x = 7493, y = 10643, d = 270, a = 235, kind = "grass", free = 1.00 },
        { x = 7578, y = 10603, d = 270, a = 255, kind = "grass", free = 1.00 },
        { x = 7762, y = 10619, d = 270, a = 295, kind = "grass", free = 1.00 },
        { x = 7839, y = 10673, d = 270, a = 315, kind = "grass", free = 1.00 },
    },
}
