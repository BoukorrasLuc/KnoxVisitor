-- Knox Visitor : l'histoire (fichier partagé : serveur, joueurs, solo). Repris de Retro Ray Gun 0.3.0.
--
-- L'histoire : en 1954, une revue pulp de Louisville publie le plan d'un pistolet à rayons, et l'Oncle Fusée le
-- montre à la télé ; personne n'y arrive (il manque deux amplis). L'armée connaît ce pistolet depuis 1957 (objet 57-E,
-- copies XM-58) ; essai n° 14 de 1962 : rien sur les vivants, la chair morte se défait ; classé. Le 4 juillet 1993 au
-- soir, le jour où l'épidémie commence (RadioData du jeu : « This thing began July 4th »), de petits visiteurs habillés
-- comme dans nos séries des années 50, avec une tarte et des « rayons de politesse » construits d'après l'émission,
-- tombent en plein feu d'artifice sur un poste de l'armée déjà installé dans les bois du comté de Knox ; la soucoupe
-- se casse en deux. Officiellement : une pluie de météores. Le poste devient la Zone Juliette. Pourquoi l'armée était
-- là reste flou (une phrase par papier, voir LORE_SENTENCES dans dev/test_lore.lua).
--
-- Ce fichier :
--   - les identifiants des objets à lire (scripts/KnoxVisitor/KV_Lore.txt) et de leurs textes ;
--   - Lore.onCreate : la fonction OnCreate de ces objets. Elle leur pose la donnée « printMedia » que le jeu lit pour
--     ouvrir sa fenêtre des imprimés (menu « Inspecter ») : comme le jeu pour ses prospectus
--     (RecipeCodeHelper.setPrintMediaInfo : {id, title, info, text} et literatureTitle = title) ;
--   - KnoxVisitor.SITE_LORE_ITEMS : les objets à mettre dans la caisse « pièces à conviction K-7 » du site du crash
--     (lue par le code du site, qui crée les objets sur le serveur) ;
--   - Lore.revealSite : la marque du site sur la carte du lecteur du rapport de la Zone Juliette, par
--     KnoxVisitor.Site.revealOnMap(player), appelée seulement si elle existe, sans jamais planter.
-- Le serveur met les objets dans le butin (server/KnoxVisitor/KV_LoreLoot.lua) ; chaque joueur affiche les textes
-- (client/KnoxVisitor/KV_LoreClient.lua).

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Lore = KV.Lore or {}
local Lore = KV.Lore

-- Les objets à lire : type de l'objet -> identifiant de l'imprimé. Clés de texte, comme celles du jeu :
--   Print_Media_<id>_title (titre), Print_Media_<id>_info (mise en page, Print_Media.json),
--   Print_Text_<id>_info (texte, Print_Text.json ; « \n » = retour à la ligne).
Lore.MEDIA = {
    TVListing1954 = "KV_TVListing1954",     -- Programme télé du 14 mars 1954 (l'Oncle Fusée)
    PawnTicket = "KV_PawnTicket",           -- Reçu du prêteur sur gages, 12 mars 1984
    ArmyMemo = "KV_ArmyMemo",               -- Note de l'armée du 6 juillet 1993 (« ressortez les XM-58 »)
    JulietReport = "KV_JulietReport",       -- Rapport du cordon, Zone Juliette (marque le site sur la carte)
    VisitorJournal = "KV_VisitorJournal",   -- Carnet de bord miniature d'un des visiteurs
    NameBadge = "KV_NameBadge",             -- Badge « Bonjour, je m'appelle : Junior »
    RadioLog = "KV_RadioLog",               -- 0.5.0 : cahier de l'opérateur radio du poste, du 4 au 6 juillet 1993
}
local OUR_IDS = {}
for _, id in pairs(Lore.MEDIA) do OUR_IDS[id] = true end

-- L'imprimé qui marque le site du crash sur la carte de celui qui le lit.
Lore.REPORT_ID = "KV_JulietReport"
Lore.REPORT_TYPE = "KnoxVisitor.JulietReport"

-- Les objets de l'histoire à mettre dans la caisse « pièces à conviction K-7 » du site (noms complets, pour
-- container:AddItem). Le code du site les crée sur le serveur ; OnCreate leur pose leur texte.
-- 0.5.0 : une entrée peut dire sa caisse (where) : le cahier de l'opérateur radio va dans la caisse J-07 de la salle
-- radio du poste d'écoute (taille L seulement : le poste n'existe qu'en L).
KV.SITE_LORE_ITEMS = { "KnoxVisitor.VisitorJournal", "KnoxVisitor.NameBadge", { type = "KnoxVisitor.RadioLog", where = "J07" } }

-- Est-ce un imprimé de ce mod ? (id = item:getModData().printMedia.id)
function Lore.isOurMedia(id)
    return type(id) == "string" and OUR_IDS[id] == true
end

-- Les clés de texte d'un imprimé.
function Lore.mediaKeys(id)
    return { id = id, title = "Print_Media_" .. id .. "_title", info = "Print_Media_" .. id .. "_info",
             text = "Print_Text_" .. id .. "_info" }
end

-- OnCreate des objets à lire (champ OnCreate des scripts) : le jeu l'appelle à la création de l'objet, sur la
-- machine qui le crée (le serveur pour le butin et la caisse du site). La donnée suit l'objet (sauvegarde, réseau).
function Lore.onCreate(item)
    if item == nil then return end
    local id = Lore.MEDIA[item:getType()]
    if not id then return end
    local md = item:getModData()
    md.printMedia = Lore.mediaKeys(id)
    md.literatureTitle = md.printMedia.title     -- « Relire » et « Lu(e) récemment », comme les imprimés du jeu
end

-- Pose la donnée si elle manque (objet créé sans passer par OnCreate) : appelée au début de la lecture, chez le
-- lecteur, pour que la fenêtre s'ouvre quand même. Rend vrai si l'objet est un de nos imprimés.
function Lore.ensureMedia(item)
    if item == nil or item.getType == nil then return false end
    local id = Lore.MEDIA[item:getType()]
    if not id then return false end
    local md = item:getModData()
    if type(md.printMedia) ~= "table" or md.printMedia.id ~= id then
        Lore.onCreate(item)
    end
    return true
end

-- ---------------------------------------------------------------- textes à afficher
-- Dans string.gsub, « % » est spécial dans le texte de remplacement : on le double.
local function literal(s)
    return (string.gsub(s, "%%", "%%%%"))
end

-- La mise en page d'un imprimé (Print_Media_<id>_info) avec son texte à la place de {texte} : dans la mise en page
-- du jeu, « ^ » est le retour à la ligne et < > séparent les éléments (PZAPI/ui/organisms/PrintMedia.lua).
function Lore.fillLayout(layout, text)
    local body = string.gsub(text, "\\n", "^")
    body = string.gsub(body, "[<>]", "")
    return (string.gsub(layout, "{texte}", literal(body)))
end

-- ---------------------------------------------------------------- la marque du site sur la carte
-- Appelée chez le lecteur à la fin de la lecture du rapport (client/KnoxVisitor/KV_LoreClient.lua).
-- KnoxVisitor.Site.revealOnMap(player) appartient au code du site : si elle n'existe pas, rien ne se passe ; une
-- erreur dedans est notée dans le journal, sans planter la lecture. Rend vrai si la fonction a été appelée sans erreur.
function Lore.revealSite(player)
    local site = KnoxVisitor and KnoxVisitor.Site      -- lu au moment de l'appel
    if type(site) ~= "table" or type(site.revealOnMap) ~= "function" then return false end
    local ok, err = pcall(site.revealOnMap, player)
    if not ok then
        print("[KnoxVisitor] lore: Site.revealOnMap error: " .. tostring(err))
        return false
    end
    return true
end
