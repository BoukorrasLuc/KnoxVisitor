"""Contrôle les scripts de véhicules d'un mod Project Zomboid B42 (règles du moteur vérifiées dans le jar 42.22.2).

Usage : python3 -I dev/check_vehicles.py [dossier media/scripts du mod]
        (par défaut : mod/Contents/mods/KnoxVisitor/42/media/scripts)
Sortie : une ligne par contrôle et par véhicule (OK / ATTENTION / ERREUR) ; code de sortie 1 s'il y a une erreur.

Règles (Knox Visitor 0.4.0, essais du 02/12/2026 ; recherche GitHub scratchpad R_github.md F7-F12) :
  1. Un « template = X » entier (sans « / ») recopie la physique du modèle (VehicleScript.LoadTemplate @537 ->
     copyPhysicsFrom @1-44) : il efface les « physics box » écrites avant et remet useChassisPhysicsCollision à vrai.
     Aucun ne doit venir après la première boîte ou après « useChassisPhysicsCollision = false ».
  2. Au plus 10 « physics box » (les suivantes sont ignorées sans message) et au plus 4 roues physiques (6 blocs
     « wheel » font planter updateBulletStatsWheel, mesuré par le bus Citaro B42, MIT).
  3. Une roue ne roule que s'il existe une pièce « Tire<roue> » (updateBulletStatsWheel) : par « template = Tire »,
     « template = Tire/part/Tire<roue> » ou un bloc « part Tire<roue> ».
  4. Hauteur de l'origine au repos = échelle x (rayon - (roue.y + model.y)) (toBullet @218-254 : roue attachée à
     roue.y + model.y + repos). La marche jusqu'à un siège vise l'étage plancher(origine.y / 2,449) sans marge
     (PathFindBehavior2.pathToVehicleSeat @506-526) : une origine au ras du sol passe sous le sol dès que le véhicule
     penche, et on ne peut plus monter. Véhicules du jeu : 0,21 à 0,46. Seulement pour les véhicules à places.
  5. Chaque roue porte au plus environ 6 000 N (maxSuspensionForce par défaut de Bullet, ~612 kg ; aucune clé de
     script) ; masse en jeu = masse du script + pièces (~ +280 kg pour un véhicule complet, ~ +60 pour une remorque).
     Répartition : ressorts égaux, plan d'appui (comme un banc d'essai statique). Un tracteur est aussi calculé avec la
     charge du pivot de chaque remorque du mod qui peut s'y atteler.
  6. Attaches : chaque attache qui en cite une autre dans canAttach doit être citée en retour (canAttachTrailer).
  7. Garde au sol d'apparition : centerOfMassOffset.y - extents.y / 2 pas sous le bas des roues (règle reprise du
     moteur par le bus Citaro).
  8. Un modèle au shader « vehiclewheel » fait d'un FBX doit avoir deux couches d'uv, la 2e égale à la 1re : un FBX
     statique donne les attributs 0 position, 1 normale, 2 + k couche d'uv k (ImportedStaticMesh.processAiScene
     @35-95) et vehiclewheel_static.vert lit ses uv à l'attribut 3 (fait pour les roues vanilla en .txt : position,
     normale, tangente, uv). Avec une seule couche, le pneu lit l'attribut 3 d'un autre modèle : rayures de l'atlas en
     jeu (pneus camouflés du convoi, 03/12/2026), invisibles dans Blender.
Les véhicules « template! = X » (copies complètes d'un véhicule du jeu) ne sont contrôlés que s'ils ont leurs roues.
"""
import os
import re
import struct
import sys
import zlib

CAP_KG = 6000 / 9.8
PARTS_KG = 280.0
TRAILER_PARTS_KG = 60.0
ORIGIN_ERR, ORIGIN_WARN = 0.15, 0.25
TIRE_TEMPLATE_PARTS = {"TireFrontLeft", "TireFrontRight", "TireRearLeft", "TireRearRight"}


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"//[^\n]*", " ", text)


def parse(text):
    """Bloc -> liste d'éléments ("kv", clé, valeur, rang) ou ("blk", en-tête, éléments, rang)."""
    pos = 0
    rank = [0]

    def block():
        nonlocal pos
        items, buf = [], []
        while pos < len(text):
            c = text[pos]
            pos += 1
            if c == "{":
                header = "".join(buf).strip()
                buf = []
                rank[0] += 1
                r = rank[0]
                items.append(("blk", header, block(), r))
            elif c == "}":
                flush(buf, items)
                return items
            elif c == "," or (c == "\n" and "=" in "".join(buf)):
                flush(buf, items)
                buf = []
            elif c == "\n":
                buf.append(" ")   # en-tête de bloc sur une ligne, « { » sur la suivante
            else:
                buf.append(c)
        flush(buf, items)
        return items

    def flush(buf, items):
        s = "".join(buf).strip()
        if "=" in s:
            k, v = s.split("=", 1)
            rank[0] += 1
            items.append(("kv", k.strip(), v.strip(), rank[0]))
        buf.clear()

    return block()


def nums(v):
    try:
        return [float(x) for x in v.split()]
    except ValueError:
        return None


def kv(items, key):
    for it in items:
        if it[0] == "kv" and it[1] == key:
            return it[2]
    return None


def blocks(items, prefix):
    return [it for it in items if it[0] == "blk" and (it[1] == prefix or it[1].startswith(prefix + " "))]


def vehicles_in(path):
    out = {}
    tree = parse(strip_comments(open(path, encoding="utf-8", errors="replace").read()))
    for mod in tree:
        if mod[0] != "blk" or not mod[1].startswith("module "):
            continue
        for it in mod[2]:
            if it[0] == "blk" and it[1].startswith("vehicle "):
                out[it[1].split()[1]] = it[2]
    return out


def models_in(path):
    """Blocs « model » des modules : nom -> éléments."""
    out = {}
    tree = parse(strip_comments(open(path, encoding="utf-8", errors="replace").read()))
    for mod in tree:
        if mod[0] == "blk" and mod[1].startswith("module "):
            for it in mod[2]:
                if it[0] == "blk" and it[1].startswith("model "):
                    out[it[1].split()[1]] = it[2]
    return out


def fbx_tree(path):
    """Nœuds d'un FBX binaire : [(nom, propriétés, enfants)] ; None si ce n'est pas un FBX binaire."""
    d = open(path, "rb").read()
    if not d.startswith(b"Kaydara FBX Binary  \x00"):
        return None
    big = struct.unpack_from("<I", d, 23)[0] >= 7500
    scal = {"Y": "<h", "C": "<?", "I": "<i", "F": "<f", "D": "<d", "L": "<q"}
    arr = {"f": "f", "d": "d", "l": "q", "i": "i", "b": "?"}

    def node(p):
        end, n, _ = struct.unpack_from("<QQQ" if big else "<III", d, p)
        p += 24 if big else 12
        nl = d[p]; p += 1
        if end == 0:
            return None, p
        name = d[p:p + nl].decode("ascii", "replace"); p += nl
        props = []
        for _ in range(n):
            t = chr(d[p]); p += 1
            if t in scal:
                props.append(struct.unpack_from(scal[t], d, p)[0]); p += struct.calcsize(scal[t])
            elif t in arr:
                ln, enc, cl = struct.unpack_from("<III", d, p); p += 12
                raw = zlib.decompress(d[p:p + cl]) if enc == 1 else d[p:p + cl]; p += cl
                props.append(struct.unpack("<%d%s" % (ln, arr[t]), raw))
            else:
                ln = struct.unpack_from("<I", d, p)[0]; p += 4
                props.append(d[p:p + ln]); p += ln
        kids = []
        while p < end:
            k, p = node(p)
            if k is None:
                break
            kids.append(k)
        return (name, props, kids), end

    out, p = [], 27
    while p < len(d):
        k, p = node(p)
        if k is None:
            break
        out.append(k)
    return out


def fbx_uv_sets(path):
    """Couches d'uv de chaque géométrie d'un FBX binaire : liste (par géométrie) de listes d'uv par coin de face."""
    tree = fbx_tree(path)
    if tree is None:
        return None
    geoms = []
    for top in tree:
        if top[0] != "Objects":
            continue
        for g in top[2]:
            if g[0] != "Geometry":
                continue
            sets = []
            for e in g[2]:
                if e[0] != "LayerElementUV":
                    continue
                f = {k[0]: k[1][0] for k in e[2] if k[1]}
                uv, idx = f.get("UV", ()), f.get("UVIndex")
                ids = idx if idx is not None else range(len(uv) // 2)
                sets.append((e[1][0], [(uv[2 * i], uv[2 * i + 1]) for i in ids]))
            geoms.append([s for _, s in sorted(sets)])
    return geoms


def wheel_loads(wheels, loads):
    """Ressorts égaux : enfoncement d = a + b x + c z (moindres carrés), somme des forces et moments = charges."""
    n = len(wheels)
    sx = sum(x for x, _ in wheels); sz = sum(z for _, z in wheels)
    sxx = sum(x * x for x, _ in wheels); szz = sum(z * z for _, z in wheels); sxz = sum(x * z for x, z in wheels)
    W = sum(m for m, _, _ in loads); Mx = sum(m * x for m, x, _ in loads); Mz = sum(m * z for m, _, z in loads)
    A = [[n, sx, sz, W], [sx, sxx, sxz, Mx], [sz, sxz, szz, Mz]]
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        if abs(A[i][i]) < 1e-9:
            return None
        for r in range(3):
            if r != i:
                f = A[r][i] / A[i][i]
                A[r] = [A[r][c] - f * A[i][c] for c in range(4)]
    a, b, c = (A[i][3] / A[i][i] for i in range(3))
    return [a + b * x + c * z for x, z in wheels]


class Report:
    def __init__(self):
        self.errors = 0

    def line(self, level, name, msg):
        if level == "ERREUR":
            self.errors += 1
        print(f"  {level:9} {name} : {msg}")


def geometry(body):
    model = (blocks(body, "model") or [None])[0]
    scale = float(kv(model[2], "scale") or 1.0) if model else 1.0
    my = (nums(kv(model[2], "offset") or "0 0 0") or [0, 0, 0])[1] if model else 0.0
    wheels = []
    for w in blocks(body, "wheel"):
        off = nums(kv(w[2], "offset") or "")
        r = kv(w[2], "radius")
        if off and r:
            wheels.append((w[1].split()[1], off, float(r)))
    return scale, my, wheels


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "mod/Contents/mods/KnoxVisitor/42/media/scripts"
    files = []
    for d, _, fs in os.walk(root):
        files += [os.path.join(d, f) for f in fs if f.endswith(".txt")]
    vehicles = {}
    for f in sorted(files):
        for name, body in vehicles_in(f).items():
            vehicles[name] = (body, os.path.relpath(f, root))
    rep = Report()
    attach = {}   # (véhicule, attache) -> ensemble canAttach
    for name, (body, _) in vehicles.items():
        for a in blocks(body, "attachment"):
            ca = kv(a[2], "canAttach")
            if ca:
                attach[(name, a[1].split()[1])] = set(x.strip() for x in ca.split(";") if x.strip())
    print(f"{len(vehicles)} véhicule(s) dans {root}")
    for name, (body, fname) in sorted(vehicles.items()):
        print(f"- {name} ({fname})")
        full_copy = any(it[0] == "kv" and it[1] == "template!" for it in body)
        scale, my, wheels = geometry(body)
        if full_copy and not wheels:
            rep.line("OK", name, "copie complète d'un véhicule du jeu (template!) : physique du jeu, rien à contrôler")
            continue
        # 1. ordre template / boîtes
        first = min([it[3] for it in body if it[0] == "blk" and it[1].startswith("physics ")] +
                    [it[3] for it in body if it[0] == "kv" and it[1] == "useChassisPhysicsCollision"
                     and it[2].lower() == "false"] + [10 ** 9])
        late = [it[2] for it in body if it[0] == "kv" and it[1] == "template" and "/" not in it[2] and it[3] > first]
        if late:
            rep.line("ERREUR", name, "« template = " + ", ".join(late) + " » après les boîtes ou leur drapeau : boîtes effacées")
        else:
            rep.line("OK", name, "aucun template entier après les boîtes de collision")
        nbox = len([it for it in body if it[0] == "blk" and it[1].startswith("physics ")])
        if nbox and kv(body, "useChassisPhysicsCollision") is None:
            rep.line("ATTENTION", name, f"{nbox} boîte(s) sans « useChassisPhysicsCollision = false » : le châssis compte aussi")
        # 2. nombres
        rep.line("ERREUR" if nbox > 10 else "OK", name, f"{nbox} boîte(s) de collision (au plus 10)")
        rep.line("ERREUR" if len(wheels) > 4 else "OK", name, f"{len(wheels)} roue(s) physique(s) (au plus 4)")
        # 3. pneus
        parts = set()
        for it in body:
            if it[0] == "kv" and it[1] == "template":
                if it[2] == "Tire":
                    parts |= TIRE_TEMPLATE_PARTS
                elif it[2].startswith("Tire/part/"):
                    parts.add(it[2].split("/")[-1])
            elif it[0] == "blk" and it[1].startswith("part "):
                parts.add(it[1].split()[1])
        missing = [w for w, _, _ in wheels if "Tire" + w not in parts]
        if missing:
            rep.line("ERREUR", name, "roue(s) sans pièce Tire<roue> (ne roulent pas) : " + ", ".join(missing))
        elif wheels:
            rep.line("OK", name, "chaque roue a sa pièce Tire<roue>")
        if not wheels:
            continue
        # 4. hauteur de l'origine
        h = min(scale * (r - (off[1] + my)) for _, off, r in wheels)
        seats = blocks(body, "passenger")
        if seats:
            lvl = "ERREUR" if h < ORIGIN_ERR else "ATTENTION" if h < ORIGIN_WARN else "OK"
            rep.line(lvl, name, f"origine à {h:.2f} au-dessus du sol au repos (places : au moins {ORIGIN_WARN}, jeu 0,21 à 0,46)")
        # 7. garde au sol d'apparition
        com = nums(kv(body, "centerOfMassOffset") or "0 0 0") or [0, 0, 0]
        ext = nums(kv(body, "extents") or "")
        bottom = min(scale * (off[1] + my - r) for _, off, r in wheels)
        if ext:
            low = scale * (com[1] - ext[1] / 2)
            rep.line("ATTENTION" if low < bottom - 1e-6 else "OK", name,
                     f"bas de la boîte extents {low:.2f}, bas des roues {bottom:.2f}")
        # 5. charge par roue
        mass = float(kv(body, "mass") or 0)
        is_trailer = "Trailer" in name
        m = mass + (TRAILER_PARTS_KG if is_trailer else PARTS_KG)
        pts = [(scale * off[0], scale * off[2]) for _, off, _ in wheels]
        cases = [("seul", [(m, scale * com[0], scale * com[2])])]
        if is_trailer:
            # l'avant d'une remorque repose sur le pivot (attelée) ou sur ses béquilles (dételée) : ses roues ne portent
            # que le reste, appliqué au milieu de ses essieux (équilibre des moments autour du pivot)
            cases = []
            wz = sum(z for _, z in pts) / len(pts)
            for a in blocks(body, "attachment"):
                off = nums(kv(a[2], "offset") or "")
                if not off or kv(a[2], "canAttach") is None:
                    continue
                pz = scale * off[2]
                share = min(1.0, max(0.0, (scale * com[2] - wz) / (pz - wz))) if pz != wz else 0.0
                cases.append((f"attelée par « {a[1].split()[1]} » ({share * 100:.0f} % sur le pivot)",
                              [(m * (1 - share), scale * com[0], wz)]))
        if not is_trailer:
            for (va, aa), can in attach.items():
                if va != name:
                    continue
                for (vb, ab), canb in attach.items():
                    if vb == name or ab not in can or vb not in vehicles:
                        continue
                    bb = vehicles[vb][0]
                    bscale, bmy, bwheels = geometry(bb)
                    bcom = nums(kv(bb, "centerOfMassOffset") or "0 0 0") or [0, 0, 0]
                    batt = [a for a in blocks(bb, "attachment") if a[1].split()[1] == ab]
                    aatt = [a for a in blocks(body, "attachment") if a[1].split()[1] == aa]
                    if not (bwheels and batt and aatt):
                        continue
                    pz = bscale * (nums(kv(batt[0][2], "offset"))[2] + 0)
                    wz = sum(bscale * off[2] for _, off, _ in bwheels) / len(bwheels)
                    bm = float(kv(bb, "mass") or 0) + TRAILER_PARTS_KG
                    share = (bscale * bcom[2] - wz) / (pz - wz) if pz != wz else 0
                    piv = max(0.0, bm * share)
                    hz = scale * (nums(kv(aatt[0][2], "offset"))[2] + 0)
                    cases.append((f"attelé à {vb} (pivot {piv:.0f} kg)", [(m, scale * com[0], scale * com[2]), (piv, 0.0, hz)]))
        for label, loads in cases:
            f = wheel_loads(pts, loads) if len(pts) >= 3 else None
            if f is None:
                continue
            mx = max(f)
            lvl = "ERREUR" if mx > CAP_KG else "ATTENTION" if mx > 0.85 * CAP_KG else "OK"
            rep.line(lvl, name, f"{label} : roue la plus chargée {mx:.0f} kg (plafond {CAP_KG:.0f} ; masse en jeu ~{m:.0f})")
    # 8. modèles au shader vehiclewheel faits d'un FBX : deux couches d'uv identiques
    print("- modèles au shader vehiclewheel")
    models_x = os.path.join(os.path.dirname(os.path.abspath(root)), "models_X")
    for f in sorted(files):
        for mname, items in sorted(models_in(f).items()):
            if (kv(items, "shader") or "").lower() != "vehiclewheel":
                continue
            mesh = kv(items, "mesh") or ""
            path = os.path.join(models_x, *mesh.split("/")) + ".fbx"
            if not os.path.exists(path):
                rep.line("ATTENTION", mname, f"maillage {mesh} : pas de .fbx dans models_X, non contrôlé")
                continue
            geoms = fbx_uv_sets(path)
            if not geoms:
                rep.line("ATTENTION", mname, f"{mesh}.fbx : pas un FBX binaire lisible, non contrôlé")
                continue
            bad = [len(g) for g in geoms if len(g) < 2]
            diff = [g for g in geoms if len(g) >= 2 and (len(g[0]) != len(g[1]) or any(
                abs(a[0] - b[0]) > 1e-6 or abs(a[1] - b[1]) > 1e-6 for a, b in zip(g[0], g[1])))]
            if bad:
                rep.line("ERREUR", mname, f"{mesh}.fbx : {min(bad)} couche d'uv ; vehiclewheel lit la 2e (attribut 3) : "
                         "pneu rayé de l'atlas en jeu")
            elif diff:
                rep.line("ATTENTION", mname, f"{mesh}.fbx : 2e couche d'uv différente de la 1re (le jeu peint la roue avec la 2e)")
            else:
                rep.line("OK", mname, f"{mesh}.fbx : {len(geoms[0])} couches d'uv, la 2e = la 1re (lue par vehiclewheel)")
    # 6. attaches réciproques
    print("- attaches")
    for (va, aa), can in sorted(attach.items()):
        for target in sorted(can):
            partners = [(vb, ab) for (vb, ab) in attach if ab == target and vb != va]
            if not partners:
                continue   # attache d'un véhicule du jeu : pas contrôlable ici
            back = [p for p in partners if aa in attach[p]]
            if not back:
                rep.line("ATTENTION", va, f"attache « {aa} » cite « {target} », qui ne la cite pas en retour")
    print(f"{rep.errors} erreur(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
