-- Knox Visitor 0.2.0 : le convoi de l'armée, côté joueur : le sous-menu de debug « Convoy ».
--
-- Clic droit sur le sol, [KV debug] > Convoy (menu commun de KV_DebugMenu.lua), seulement en mode -debug ou pour un
-- administrateur : poser le convoi attelé (tracteur M-994 + remorque M-377 avec la moitié B), l'avant du tracteur au
-- coin nord-ouest de la case visée, en marchant vers le nord, l'est, le sud ou l'ouest. Le convoi fait environ
-- 15 cases de long derrière ce point : viser un terrain plat et dégagé.
-- Le menu ne fait que demander (sendClientCommand, aussi en solo : SinglePlayerClient -> SinglePlayerServer ->
-- OnClientCommand) ; c'est le serveur (server/KnoxVisitor/KV_SiteServer.lua, S.onConvoyDebug) qui vérifie les
-- droits et pose. En multijoueur, sa réponse revient par « convoyDebugDone » et le personnage la dit.
-- Les textes de ce menu sont en anglais, sans traduction : c'est un outil de test.

require "KnoxVisitor/KV_DebugMenu"

KnoxVisitor = KnoxVisitor or {}
local KV = KnoxVisitor

local Client = KV.ConvoyClient or {}
KV.ConvoyClient = Client

Client.MODULE = "KnoxVisitor"
Client.COMMAND = "convoyDebug"
Client.REPLY = "convoyDebugDone"
Client.HEADINGS = { { "N", "north" }, { "E", "east" }, { "S", "south" }, { "W", "west" } }

function Client.send(player, args)
    sendClientCommand(player, Client.MODULE, Client.COMMAND, args)
end

-- Sous-menu « Convoy » : x, y = case visée.
function Client.buildDebugMenu(sub, player, x, y)
    for _, h in ipairs(Client.HEADINGS) do
        sub:addOption("Place army convoy (hitched) here, heading " .. h[2], player, Client.send,
            { x = x, y = y, heading = h[1] })
    end
    -- 0.4.0 : le tracteur seul et la remorque seule, à leur place dans le convoi vers le nord (essai de conduite)
    sub:addOption("Place army tractor alone here, heading north", player, Client.send,
        { x = x, y = y, heading = "N", only = "tractor" })
    sub:addOption("Place lowboy trailer alone here, heading north", player, Client.send,
        { x = x, y = y, heading = "N", only = "trailer" })
    -- 0.4.0, ESSAI : le convoi avec une remorque d'essai (KV_Convoy.txt T1 à T3), pour trouver ce qui bloque l'attelage
    sub:addOption("TEST 1: convoy with light trailer, heading north", player, Client.send, { x = x, y = y, heading = "N", test = "T1" })
    sub:addOption("TEST 2: convoy with single-box trailer, heading north", player, Client.send, { x = x, y = y, heading = "N", test = "T2" })
    sub:addOption("TEST 3: convoy hitched further back, heading north", player, Client.send, { x = x, y = y, heading = "N", test = "T3" })
end

function Client.onServerCommand(module, command, args)
    if module ~= Client.MODULE or command ~= Client.REPLY then return end
    local player = getSpecificPlayer(0)
    if player ~= nil and type(args) == "table" and type(args.text) == "string" then player:Say(args.text) end
end

KV.DebugMenu.register("Convoy", 15, function(...) return Client.buildDebugMenu(...) end)
if not Client.installed then
    Client.installed = true
    Events.OnServerCommand.Add(function(...) return Client.onServerCommand(...) end)
end
