# Knox Visitor : chevauchement des cellules des mods de carte connus avec les 9 endroits du site (centre ± 110 cases).
# Usage : python3 -I dev/cartes/mods_de_carte.py [liste des cellules vanilla X_Y, une par ligne]
# Données : docs/mods_de_carte.md (recherche du 01/12/2026, cellules B42 de 256 × 256 cases).
import math, sys
LOCS = {'A':(9904,10672),'B':(11440,8416),'C':(8656,8992),'D':(6821,7360),'E':(6400,11008),
        'F':(4864,5920),'G':(2944,11776),'H':(10192,14032),'I':(7648,10864)}
Z = 110   # zone half-size
NEAR = 300

def rng(x0,x1,y0,y1): return [(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
def lst(s): return [tuple(int(v) for v in p.replace('x','_').replace(',','_').split('_')) for p in s.split()]

# (name, id, grid size, cells, note)
M = [
 # ---- B42 cell lists (Workshop description, B42 grid 256) ----
 ('Grapeseed [B42 Unstable Remake]','2463499011',256, lst('23x43 23x44 24x43 24x44 24x45')+rng(25,29,42,45),'B42 list'),
 ('Grapeseed (B41 legacy)','2463499011',300, rng(21,24,36,38),'B41 list'),
 ('Raven Creek B42 (portage)','3484263516',256, rng(16,23,59,69)+rng(24,25,56,69),'B42 list'),
 ('[B42] Chestown','2840889213',256, [(18,26)],'B42'),
 ('Rabbit Hash B42','2815966702',256, rng(35,37,28,29),'B42'),
 ('Petroville B42','2886261613',256, rng(41,44,45,49),'B42'),
 ('Tikitown B42 (fil Map Cells)','3037854728',256, rng(25,30,26,30),'B42 thread'),
 ('Tikitown B41','3037854728',300, lst('23,23 23,24 23,25 24,23 24,24 24,25 25,23 25,24'),'B41'),
 ('Constown (B42)','3480990544',256, rng(19,24,42,44),'B42'),
 ('RaccoonCityB42','3388468313',256, rng(33,34,33,34),'B42'),
 ('Taylorsville B42','3134394569',256, lst('35x26 35x27 36x25 36x26 36x27 37x24 37x25 37x26 37x27 37x28 37x29 38x24 38x25 38x26 38x27 38x28 38x29 39x25 39x26 39x27 39x28 39x29 40x25 40x26 40x27'),'B42'),
 ('AnruisiTown','3659676359',256, rng(40,42,37,39),'B42'),
 ('Greenleaf B42 version','3602388131',256, rng(24,26,39,42),'B42'),
 ('Estate 39','3606927986',256, rng(32,33,38,39),'B42'),
 ('Haven Fall [B42]','3728357493',256, rng(14,16,29,30),'B42'),
 ('Willowbrook Bastion (cadre englobant)','3479667649',256, rng(29,31,32,33),'B42 bbox'),
 ('Fort Preston','3496507146',256, rng(33,36,42,44),'B42'),
 ('Cathaya Valley 2.0 B42','3576150391',256, rng(28,29,49,51),'B42'),
 ('Maplewood [B42]','3644794945',256, rng(31,32,32,33),'B42'),
 ('Fort Waterfront B42','3486814612',256, rng(39,41,42,43),'B42'),
 ("Xixi's Serene Cottage",'3685508479',256, [(25,27)],'B42'),
 ('Chinatown B42 version','3703704021',256, rng(43,44,33,36),'B42'),
 ('Chinatown Expansion B42 version','3703704638',256, rng(42,43,32,35),'B42'),
 ('Begonia Town','3736155379',256, rng(44,48,29,30),'B42'),
 ('Park Rangers HQ (cellule 42,32 annoncee)','1926271814',256, [(42,32)],'B42'),
 ('Park Rangers HQ (cellule de 11050,8253)','1926271814',256, [(43,32)],'B42'),
 ('Clover Lake','3759558202',256, rng(37,38,35,38)+rng(37,37,31,35),'B42'),
 ('New Hartburg','3741334453',256, rng(24,28,42,45),'B42'),
 ('Fort JadeLake','3537326669',256, rng(43,44,33,35),'B42'),
 ('Iris Eyot','3545473388',256, rng(14,15,37,37),'B42'),
 ('Dawn Town','3666180085',256, [(10,27)],'B42'),
 ("Erika's Furniture Store B42",'3363546437',256, rng(44,45,31,32),'B42'),
 ('Muldraugh Fire Department [B42]','3585472912',256, rng(41,42,35,36),'B42'),
 ('Muldraugh 1993 B42','3701834205',256, rng(41,43,35,42),'B42'),
 ('Falcon Ridge B42','3747335481',256, [(41,51)]+rng(41,45,52,55),'B42'),
 ('SHELTER Echo Creek B42','3450258411',256, rng(12,14,41,42),'B42'),
 ('West Point Military Tugboat B42','3673222028',256, [(45,25),(46,25)],'B42'),
 ('New Ellroy and Shadyside B42','3747339147',256, rng(20,23,39,40),'B42'),
 ('West Point Expansion B42','3475754603',256, rng(46,51,25,29),'B42'),
 ('Coryerdon B42 (3502623745)','3502623745',256, lst('28_22 28_23 29_22 29_23 30_22 30_23 30_24 30_25 30_26 31_22 31_23 31_24 31_25 31_26 32_22 32_23 32_24 32_25 32_26 32_27 32_28 33_22 33_23 33_24 33_25 33_26 33_27 33_28 34_22 34_23 34_24 34_25 34_26 34_27 34_28 35_22 35_23 35_24 35_25 35_26 35_27 35_28 36_22 36_23 36_24 36_25 37_22 37_23 37_24 38_22 38_23 38_24 39_22 39_23 39_24 40_22 40_23 40_24 41_22 41_23 41_24'),'B42'),
 ('Camden County B42 (cadre)','3504080284',256, rng(50,73,33,57),'B42 bbox'),
 ('Louisville Quarantine Zone','2934132344',256, rng(52,54,15,16),'B42'),
 ('Hazelnut Manor','3495993590',256, [(41,22)],'B42?'),
 ('Muldraugh West outskirts Shipping (si B42)','2872461779',256, [(32,32)],'grille ?'),
 ('Muldraugh West outskirts Shipping (si B41)','2872461779',300, [(32,32)],'grille ?'),
 # ---- Arcadia B42 ports ----
 ('ARC Bedford Falls [B42]','3840538889',256, rng(52,56,29,30)+rng(53,56,31,32)+rng(52,56,33,37)+rng(50,56,38,41)+rng(49,56,42,44)+rng(52,56,45,51),'B42'),
 ('ARC Fort Redstone [B42]','3840538854',256, rng(21,23,43,47),'B42'),
 ('ARC Lake Ivy Township [B42]','3840538897',256, rng(33,37,37,41),'B42'),
 ('ARC Raven Creek [B42]','3840538918',256, rng(24,25,56,58)+rng(16,25,59,69),'B42'),
 ('ARC Eerie Country [B42]','3840538847',256, rng(44,63,52,71),'B42'),
 ('ARC Eerie to Bedford Road','3840538840',256, rng(56,56,44,52),'B42'),
 ('ARC Fort Knox [B42]','3840538850',256, rng(55,69,44,44)+rng(67,69,45,50)+rng(63,77,51,70),'B42'),
 ('ARC Over the River [B42]','3840538906',256, rng(43,48,11,12)+rng(43,46,13,14)+rng(43,48,15,23)+rng(43,46,24,25),'B42'),
 ('ARC Coryerdon B42','3840538886',256, rng(28,41,22,22)+rng(28,42,23,23)+rng(30,41,24,24)+rng(30,36,25,25)+rng(31,35,26,26)+rng(32,35,27,28),'B42'),
 ('ARC Big Bear Lake + Tikitown (BBL)','3840538944',256, rng(16,24,26,31),'B42'),
 ('ARC Big Bear Lake + Tikitown (Tikitown)','3840538944',256, rng(25,30,26,30),'B42'),
 ('Big Bear Lake [ALPHA][B42] (grille 300 annoncee)','3816175183',300, rng(12,19,23,28),'B42 mais cellules 300'),
 # ---- B41 only (grid 300) ----
 ('Big Bear Lake (B41)','2917162495',300, rng(16,22,23,26),'B41'),
 ('Lake Ivy Township (B41)','2252982049',300, rng(29,31,32,34),'B41'),
 ('Kingsmouth in KY (B41)','2434339338',300, rng(10,13,14,17),'B41'),
 ("Ed's Auto Salvage (B41)",'2485420813',300, [(29,28)],'B41'),
 ('Blackwood (B41)','2536865912',300, [(26,35)],'B41'),
 ('Little Township (B41)','2542249811',300, [(27,28)],'B41'),
 ('Road Fort Knox-Bedford Falls (B41)','2595785944',300, rng(45,45,38,43),'B41'),
 ('Pitstop (B41)','2597946327',300, lst('46x4 47x4 30x35 30x36 30x37 30x38 31x37 31x38 32x37 32x38'),'B41'),
 ('Ekron mod (B41)','2712480036',300, rng(23,24,27,28),'B41'),
 ('West Point Trailer Park (B41)','2721653030',300, [(38,24)],'B41'),
 ('Chinatown KY 2.0 (B41)','2730975264',300, [(37,29)],'B41'),
 ('C.O.N. Research (B41)','2766626985',300, [(31,42)],'B41'),
 ('March Ridge Expansion (B41)','2778676843',300, [(32,42)],'B41'),
 ('West Point Fire Dept (B41)','2787439893',300, [(37,23)],'B41'),
 ('Muldraugh Fire Dept (B41)','2789097802',300, [(35,35)],'B41'),
 ('Riverside Fire Dept (B41)','2799120190',300, [(22,17)],'B41'),
 ('Trelai 4x4 Riverside Exp. (B41, 4x4 deduit)','2800337234',300, rng(22,25,22,25),'B41 deduit'),
 ('Fort Rock Ridge (B41)','2806456685',300, rng(22,23,20,21),'B41'),
 ('Research Facility KY (B41)','2807152393',300, rng(18,19,41,42),'B41'),
 ('Elysium Island (B41)','2819655145',300, rng(35,35,21,22),'B41'),
 ('Ashenwood (B41)','2820363371',300, rng(38,38,37,38),'B41'),
 ('Rosewood Military Hospital (B41)','2847283719',300, [(25,38)],'B41'),
 ('Utopia (B41)','2868565253',300, [(24,32)],'B41'),
 ('Overlook Hotel (B41)','2881386527',300, [(15,21)],'B41'),
 ('Monmouth County (B41)','2887123503',300, rng(39,42,26,29),'B41'),
 ('Rosewood VHS & Gun (B41)','2922087098',300, [(27,40)],'B41'),
 ("Xonic's Mega Mall (B41)",'1713269594',300, [(37,28)],'B41 (3 cellules, 1 seule nommee)'),
 ('Over the River (B41)','926737806',300, rng(38,39,19,20),'B41 (cellules citees)'),
 ('Chestown (B41)','2840889213',300, [(15,22)],'B41'),
 ('Petroville (B41)','2886261613',300, rng(35,37,39,41),'B41'),
 ('Taylorsville (B41)','3134394569',300, lst('31x21 32x21 33x21 34x21 30x22 31x22 32x22 33x22 34x22 30x23 31x23 32x23 33x23 34x23 32x24 33x24'),'B41'),
 ('Rabbit Hash (B41)','2815966702',300, rng(30,31,24,24),'B41'),
 ('Falcon Ridge (B41)','3432157785',300, [(35,44)]+rng(35,39,45,48),'B41'),
 ('New Ellroy (B41)','3369295980',300, rng(17,20,33,34),'B41'),
 ('Begonia Town (B41 cells)','3736155379',300, rng(38,40,26,26),'B41'),
 ('Maplewood (B41)','3644794945',300, [(27,28)],'B41'),
 ("Erika's Furniture (B41)",'3363546437',300, [(38,27)],'B41'),
 ('Clover Lake (cellules 300)','3759558202',300, rng(32,32,30,32)+rng(31,31,26,29)+[(32,29)],'300'),
]

def rect(cells, g):
    return [(cx*g, cx*g+g-1, cy*g, cy*g+g-1) for cx,cy in cells]

def dist(r, x, y):
    x0,x1,y0,y1 = r
    zx0,zx1,zy0,zy1 = x-Z, x+Z, y-Z, y+Z
    dx = max(0, x0-zx1, zx0-x1); dy = max(0, y0-zy1, zy0-y1)
    return math.hypot(dx,dy)

out=[]
for name,i,g,cells,note in M:
    hits=[]
    for k,(x,y) in LOCS.items():
        d=min(dist(r,x,y) for r in rect(cells,g))
        cen=any(r[0]<=x<=r[1] and r[2]<=y<=r[3] for r in rect(cells,g))
        if d==0: hits.append(f"{k}:RECOUVRE{'(centre)' if cen else ''}")
        elif d<NEAR: hits.append(f"{k}:proche({int(d)})")
    xs=[c[0] for c in cells]; ys=[c[1] for c in cells]
    tiles=(min(xs)*g, max(xs)*g+g-1, min(ys)*g, max(ys)*g+g-1)
    # nearest distance overall for info
    best=min((min(dist(r,x,y) for r in rect(cells,g)),k) for k,(x,y) in LOCS.items())
    print(f"{name} | {i} | grille {g} | cellules x{min(xs)}-{max(xs)} y{min(ys)}-{max(ys)} ({len(cells)}) | cases x{tiles[0]}-{tiles[1]} y{tiles[2]}-{tiles[3]} | {', '.join(hits) or 'loin'} | plus proche {best[1]}={int(best[0])}")

# extra entries from comments / threads
M2 = [
 ('Frogtown (cellules donnees par un joueur)','3449473111',256, rng(11,15,26,29),'commentaire'),
 ('EchoCreek MilitaryBase (2 cellules vues par un joueur)','3476333350',256, [(13,42),(14,42)],'commentaire partiel'),
 ('Nekomata Ridge (1 cellule citee)','3782173659',256, [(46,32)],'commentaire partiel'),
 ('Daisy County B42 (joueur)','3390753141',256, rng(38,41,28,31),'commentaire'),
 ('Nettle Township B42 (joueur)','3391349130',256, rng(25,28,35,37),'commentaire'),
 ('VaultTec B42 (cellules en conflit citees)','3697082724',256, [(23,42),(24,41),(24,42)],'commentaire partiel'),
 ('Fort Redstone B42 (3824812561, joueurs)','3824812561',256, rng(21,23,43,47)+rng(18,19,37,40),'commentaires'),
 ('Blackwood B42 port (joueur)','3820667986',256, [(30,40),(31,41),(30,42),(31,42)],'commentaire partiel'),
 ('Rosewood Expansion (B41, joueurs)','2718350686',300, rng(27,28,36,37),'commentaires'),
 ('Speck (B41)','2938016617',300, [(30,41)],'B41'),
 ('Yanghu Town (point 11229,8805 seulement)','3638880637',256, [(43,34)],'point signale'),
 ('Safeharbor Garrison (points de spawn)','3522517059',256, [(45,42),(48,42)],'points 11768,10967 et 12457,10780'),
]
vanilla=set(tuple(map(int,l.split('_'))) for l in open(sys.argv[1]).read().split()) if len(sys.argv)>1 else set()
print('\n#### extra')
for name,i,g,cells,note in M2:
    hits=[]
    for k,(x,y) in LOCS.items():
        d=min(dist(r,x,y) for r in rect(cells,g))
        cen=any(r[0]<=x<=r[1] and r[2]<=y<=r[3] for r in rect(cells,g))
        if d==0: hits.append(f"{k}:RECOUVRE{'(centre)' if cen else ''}")
        elif d<NEAR: hits.append(f"{k}:proche({int(d)})")
    best=min((min(dist(r,x,y) for r in rect(cells,g)),k) for k,(x,y) in LOCS.items())
    print(f"{name} | {', '.join(hits) or 'loin'} | plus proche {best[1]}={int(best[0])}")
if vanilla:
    print('\n#### ajoute / remplace (B42 grid only)')
    for name,i,g,cells,note in M+M2:
        if g!=256: continue
        inside=sum(1 for c in cells if c in vanilla); out=len(cells)-inside
        print(f"{name}: remplace {inside}, ajoute {out}")
