-- Knox Visitor : affichage des papiers de l'histoire chez le joueur (programme télé de 1954, reçu du prêteur, note et
-- rapport de l'armée, journal du visiteur, badge de Junior). Repris de Retro Ray Gun 0.3.0 (RRG_LoreClient.lua).
--
-- Le jeu ouvre un imprimé à la fin de la lecture (ISReadABook:perform -> displayPrintMedia, chez le joueur) : il prend
-- le titre, la mise en page et le texte par getText(clé) (shared/TimedActions/ISReadABook.lua, displayPrintMedia) et
-- les donne à sa fenêtre PZAPI.UI.PrintMedia (vue « image » : la feuille ; bouton carnet : le texte seul).
-- Notre mise en page (Print_Media.json) a un repère {texte} : le texte lui-même (Print_Text.json), écrit sur la
-- feuille (un seul texte à traduire pour les deux vues). Pour nos imprimés seulement, getText est remplacé le temps
-- de cet appel par une version qui remplit ce repère, puis remis tel quel (même en cas d'erreur). Les imprimés du jeu
-- et des autres mods ne passent pas par là.
--
-- Après l'affichage du rapport de la Zone Juliette, KnoxVisitor.Lore.revealSite(lecteur) marque le site du crash sur
-- la carte de ce joueur (KnoxVisitor.Site.revealOnMap). En multijoueur, chacun pour soi : c'est le jeu du lecteur qui
-- le fait.
--
-- Au début de la lecture (ISReadABook:start), un de nos objets sans donnée « printMedia » la reçoit (objet créé sans
-- OnCreate) : la fenêtre s'ouvre quand même.

require "TimedActions/ISReadABook"
require "KnoxVisitor/KV_Lore"

local Lore = KnoxVisitor.Lore

-- Les trois textes d'un de nos imprimés, prêts à afficher : titre, mise en page remplie, texte.
-- getTextFn : la vraie fonction getText du jeu.
function Lore.mediaTexts(val, getTextFn)
    local text = getTextFn(val.text)
    local layout = Lore.fillLayout(getTextFn(val.info), text)
    return getTextFn(val.title), layout, text
end

function Lore.wrapReader()
    if not ISReadABook or not ISReadABook.displayPrintMedia or ISReadABook.KV_loreWrapped then return false end
    ISReadABook.KV_loreWrapped = true

    local originalStart = ISReadABook.start
    if originalStart then
        ISReadABook.start = function(self, ...)
            pcall(Lore.ensureMedia, self.item)
            return originalStart(self, ...)
        end
    end

    local original = ISReadABook.displayPrintMedia
    ISReadABook.displayPrintMedia = function(self, ...)
        local item = self.item
        local val = item and item:hasModData() and item:getModData().printMedia or nil
        if not (type(val) == "table" and Lore.isOurMedia(val.id)) then return original(self, ...) end
        local realGetText = getText
        local _, layout, text = Lore.mediaTexts(val, realGetText)
        getText = function(key, ...)
            if key == val.text then return text end
            if key == val.info then return layout end
            return realGetText(key, ...)
        end
        local ok, err = pcall(original, self, ...)
        getText = realGetText
        if val.id == Lore.REPORT_ID then
            Lore.revealSite(self.character)
        end
        if not ok then error(err) end
    end
    return true
end

Lore.wrapReader()
