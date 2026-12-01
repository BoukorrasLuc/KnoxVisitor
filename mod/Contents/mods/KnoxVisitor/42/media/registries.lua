-- Knox Visitor : identifiants déclarés avant que le jeu lise les scripts (obligatoire depuis la 42.13).
-- Ce fichier doit s'appeler exactement media/registries.lua.

-- La « munition » du Rayon du Visiteur : une charge interne, qui n'existe jamais comme objet dans le jeu normal.
-- "knoxvisitor:visitor_ray_charge" correspond à l'objet KnoxVisitor.VisitorRayCharge (scripts/KnoxVisitor/KV_Items.txt).
-- Le préfixe "knoxvisitor:" évite qu'un autre mod déclare le même identifiant.
AmmoType.register("knoxvisitor:visitor_ray_charge", "KnoxVisitor.VisitorRayCharge")
