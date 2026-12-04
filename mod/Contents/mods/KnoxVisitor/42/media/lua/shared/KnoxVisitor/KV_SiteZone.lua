-- Knox Visitor 0.4.0 : la zone du site pour les zombies de la région (« que des militaires, en combinaison contre les
-- maladies », essai du joueur du 02/12/2026).
--
-- Les zombies ordinaires de la région (ceux que le jeu fait naître ou passer sur le site, pas les nôtres) sont habillés
-- par le jeu selon la zone de leur case (vérifié avec dev/jdis.py, jeu 42.22.2) :
--   - en solo, à leur premier affichage : ZombiesZoneDefinition.dressInRandomOutfit @8-106 (case actuelle du zombie) ;
--   - sur un serveur, dès leur création : VirtualZombieManager.createZombieOutsideWorld @86-107 ->
--     ZombiesZoneDefinition.pickPersistentOutfit @0-35 ; les joueurs reçoivent ensuite ce numéro de tenue et ne lisent
--     jamais les zones (ModelManager.dressInRandomOutfit @29-61).
-- La zone est cherchée par getDefinitionZoneAt @0-84 : d'abord une zone de type « ZombiesType » dont le nom est une
-- entrée de la table Lua ZombiesZoneDefinition. Le jeu relit cette table (ZombiesZoneDefinition.init @12-113) après
-- chaque fichier Lua chargé (LuaManager.RunLuaInternal @266-267 : dirty) : un mod peut y ajouter sa définition.
--
-- Pourquoi pas la définition « Army » du jeu : ses chances font 2 + 2 + 5 + 5 + 1 = 15 (media/lua/shared/NPCs/
-- ZombiesZoneDefinition.lua:1248-1277) et le tirage se fait sur 100 tant que le total ne dépasse pas 100
-- (getRandomOutfitInSetList @36-61) : 85 % de « rien », donc une tenue civile ordinaire (dressInRandomOutfit @39-85).
-- Ici le total dépasse 100 : le tirage se fait sur le total, toujours une de nos tenues.
-- Chaque tenue existe pour les deux sexes (sinon ZombiesZoneDefinition.applyDefinition @38-50 prend une tenue civile au
-- hasard : OutfitManager.GetRandomOutfit) ; dev/test_site.lua le contrôle dans les deux clothing.xml.
-- Champs lus (initZone @13-50, initOutfit @10-104) ; une clé absente vaut -1 (KahluaTableImpl.rawgetInt @42-43), et
-- chanceToSpawn = -1 veut dire « toujours » (pickDefinition @120-126). maleChance = 70 : 70 % forcés en hommes, les
-- autres à pile ou face (pickDefinition @323-356) : environ 15 % de femmes, comme les soldats KV_ArmyCombat du plan.
-- Ajouter cette entrée ne change pas les numéros des tenues d'une partie en cours : les tenues « custom » des zones
-- viennent après celles des clothing.xml (PersistentOutfits.init @82-105, initOutfit @44-54).
--
-- La zone elle-même (un rectangle sur le site et son poste, plus une marge) est posée par le serveur et en solo à
-- OnLoadedMapZones (server/KnoxVisitor/KV_SiteServer.lua, S.ensureZone). Les zones sont enregistrées avec la carte
-- (map_zone.bin : IsoMetaGrid.save @14-23, saveZone @36-69) et reviennent avant OnLoadedMapZones (IsoWorld.init
-- @3157-3178 -> IsoMetaGrid.loadZone) : le serveur cherche la sienne avant d'en poser une. Sans Knox Visitor, une zone
-- restée dans la sauvegarde ne fait rien (getDefinitionZoneAt ignore un nom inconnu, @60-79).
-- Kahlua : pas de next(), pas de math.random ; aucune chaîne non ASCII dans le code.

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor
KV.Site = KV.Site or {}
local Site = KV.Site

Site.ZONE_NAME = "KV_Site"          -- nom de la zone et de sa définition
Site.ZONE_TYPE = "ZombiesType"      -- type des zones de tenues du jeu (objects.lua des cartes : type = "ZombiesType")
Site.ZONE_MARGIN = 8                -- cases autour du rectangle du plan (lisière comprise)

ZombiesZoneDefinition = ZombiesZoneDefinition or {}   -- comme le jeu (ZombiesZoneDefinition.lua:1)
-- 0.4.0, « tous les types de militaires » (choix du joueur du 02/12/2026) : les mêmes parts que nos zombies du site
-- (KV_SitePlan.lua, P.SHARES et P.MIX), sur 200 : soldats en casque 45 %, en masque à gaz 18 %, combinaisons kaki de
-- l'armée 22 %, combinaisons jaunes du jeu 15 %. Le tirage de la zone ne connaît pas la distance à la soucoupe : ici
-- les jaunes et les kaki sont mêlés partout. 0.4.1 : les soldats sont en ArmyCamoGreen du jeu (plus de masque à gaz).
ZombiesZoneDefinition.KV_Site = {                       -- la clé = Site.ZONE_NAME (contrôlé par le banc)
    maleChance = 70,
    -- 0.4.1 (essai du joueur du 03/12/2026 : des soldats en culotte au site) : la tenue militaire de base du jeu remplace KV_ArmyCombat et KV_ArmyNBC
    ArmyCamoGreen = { name = "ArmyCamoGreen", chance = 126 },  -- soldats : 63 %
    KV_HazmatArmy = { name = "KV_HazmatArmy", chance = 44 },   -- combinaisons NBC kaki de l'armée : 22 %
    HazardSuit = { name = "HazardSuit", chance = 30 },         -- combinaisons jaunes du jeu : 15 % ; total 200 > 100
}
