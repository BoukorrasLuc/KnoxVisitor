-- Knox Visitor 0.1 (lot « coeur ») : le Coeur du Visiteur, source d'énergie extraterrestre sans fin (fichier partagé :
-- serveur, joueurs, solo).
--
-- Le coeur est un vrai générateur du jeu (IsoGenerator) avec SA tuile, « knoxvisitor_core_01_0 », créée ici en Lua
-- quand le jeu charge les tuiles (sans TileZed, sans .pack ni .tiles). Choix et preuves : docs/coeur.md.
--   1. OnInitWorld : la valeur « KV_Core » est ajoutée aux valeurs connues de la propriété GeneratorSound
--      (IsoWorld.PropertyValueMap), avant que le jeu ne fabrique sa table des propriétés
--      (IsoWorld.init : OnInitWorld @2130, puis GenerateTilePropertyLookupTables @2550). Sans cela,
--      PropertyContainer.set donnerait la première valeur connue (« OldGenerator »).
--   2. OnLoadedTileDefinitions (IsoWorld.init @2704, juste après les tuiles du jeu et des mods) :
--      IsoSpriteManager.AddSprite(nom, id) crée la tuile avec un numéro fixe (elle est sauvée par ce numéro,
--      IsoObject.save) ; setName (getGeneratorItemType lit le nom) ; texture 2D de secours ; propriétés
--      GeneratorSound = KV_Core (sons media/sound/KV_Core*.wav) et BlocksPlacement (comme la tuile vanilla).
--   3. Juste après l'événement, IsoWorld.loadedTileDefinitions -> SpriteModelManager.initSprites relie la tuile au
--      modèle 3D par son nom (common/media/spriteModels.txt, comme les radios et les rampes du jeu).
--
-- Interface : KnoxVisitor.Core.prepareNew(item) prépare un coeur neuf (appelé par le lot « port » pour la caisse K-7).
--
-- Kahlua : ni next, ni goto, ni math.random ; aucune chaîne non ASCII (les textes passent par les traductions).

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

local Core = KV.Core or {}
KV.Core = Core

Core.MODULE = "KnoxVisitor"                 -- module des scripts et des commandes réseau
Core.ITEM = "KnoxVisitor.VisitorCore"
Core.TILESET = "knoxvisitor_core_01"
Core.SPRITE = "knoxvisitor_core_01_0"
-- Numéro de la tuile = IsoWorld.getSpriteID(fichier, jeu, case) pour un fichier de mod : 1048576 + (fichier - 2) *
-- 262144 + (jeu - 1) * 512 + case. Fichier 7919 (comme un « tiledef » de mod, de 100 à 8189), jeu 512 (le dernier :
-- un autre mod devrait avoir 512 jeux de tuiles avec ce même numéro pour tomber dessus), case 0.
-- Ne jamais le changer : les parties sauvées gardent ce numéro.
Core.TILE_FILE = 7919
Core.TILE_SET = 512
Core.TILE_INDEX = 0
Core.SPRITE_ID = 1048576 + (Core.TILE_FILE - 2) * 262144 + (Core.TILE_SET - 1) * 512 + Core.TILE_INDEX
Core.SOUND_PREFIX = "KV_Core"
Core.TILE_TEXTURE = "media/textures/KnoxVisitor/KV_CoreTile.png"
Core.MAX_FUEL = 10.0                        -- IsoGenerator.getMaxFuel, en dur

local function log(msg)
    print("[KnoxVisitor] core: " .. tostring(msg))
end
Core.log = log

-- Option de partie (page Knox Visitor). Une partie qui ne la connaît pas prend la valeur par défaut.
function Core.sandbox(name, default)
    local vars = SandboxVars and SandboxVars.KnoxVisitor
    if vars and vars[name] ~= nil then return vars[name] end
    return default
end

-- Vrai : énergie sans fin (le serveur garde le coeur plein, neuf et sans fumées). Faux : un générateur discret.
function Core.enabled()
    return Core.sandbox("CoreEnabled", true) ~= false
end

function Core.isCoreSprite(sprite)
    return sprite ~= nil and sprite:getName() == Core.SPRITE
end

-- Un objet du monde est un coeur si c'est un générateur qui porte la tuile du coeur.
function Core.isCore(obj)
    if obj == nil or not instanceof(obj, "IsoGenerator") then return false end
    return Core.isCoreSprite(obj:getSprite())
end

-- Prépare un coeur neuf (objet d'inventaire) : état au maximum, réservoir plein (IsoGenerator.setInfoFromItem lit
-- modData.fuel une fois posé). Retourne vrai si l'objet est bien un coeur.
function Core.prepareNew(item)
    if item == nil or item:getFullType() ~= Core.ITEM then return false end
    item:setCondition(item:getConditionMax())
    local md = item:getModData()
    md.fuel = Core.MAX_FUEL
    md.KV_core = true
    return true
end

---------------------------------------------------------------------------------------------------
-- La tuile du coeur.

function Core.registerSoundValue()
    local map = IsoWorld.PropertyValueMap
    if map == nil then
        log("IsoWorld.PropertyValueMap missing: core sounds will be wrong")
        return
    end
    local values = map:get("GeneratorSound")
    if values == nil then
        values = ArrayList.new()
        map:put("GeneratorSound", values)
    end
    if not values:contains(Core.SOUND_PREFIX) then values:add(Core.SOUND_PREFIX) end
end

function Core.registerTile(manager)
    manager = manager or IsoSpriteManager.instance
    local spr = manager:AddSprite(Core.SPRITE, Core.SPRITE_ID)
    -- AddSprite garde le numéro d'une tuile du même nom déjà créée sans numéro : on remet le nôtre
    if spr:getID() ~= Core.SPRITE_ID then IsoSprite.setSpriteID(manager, Core.SPRITE_ID, spr) end
    spr:setName(Core.SPRITE)
    spr:LoadSingleTexture(Core.TILE_TEXTURE)  -- image 2D si le modèle 3D manque (rien sur un serveur sans écran)
    local props = spr:getProperties()
    props:set("GeneratorSound", Core.SOUND_PREFIX, false)
    props:set("BlocksPlacement", "")
    props:CreateKeySet()
    if props:get("GeneratorSound") ~= Core.SOUND_PREFIX then
        log("GeneratorSound of the core tile is " .. tostring(props:get("GeneratorSound")))
    end
    Core.tileReady = spr:getID() == Core.SPRITE_ID
    log("tile " .. Core.SPRITE .. " id " .. tostring(spr:getID()))
    return spr
end

Events.OnInitWorld.Add(Core.registerSoundValue)
Events.OnLoadedTileDefinitions.Add(Core.registerTile)
