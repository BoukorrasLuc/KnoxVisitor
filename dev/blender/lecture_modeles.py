"""Lecture des modèles 3D pour les scripts Blender du mod (étude et rendus seulement ; rien n'est copié dans le mod).

  - read_fbx(path) : FBX binaire (lecteur de Blender, io_scene_fbx.parse_fbx) ou texte (lu ici, Blender ne l'importe
    pas) -> réglages globaux, objets (Lcl..., PreRotation), géométries (sommets bruts, triangles, uv de la couche 0) ;
  - node_matrix / node_meshes : sommets passés par les transformations des objets (« espace des nœuds », comme le
    chargeur Assimp du jeu) ;
  - read_x(path) : .x texte (DirectX) -> sommets, faces, normales, uv (v vers le bas, comme le fichier) ;
  - read_pzmesh(path) : ancien format texte « # Project Zomboid Mesh » (media/models/*.txt, roues vanilla).
"""
import math, re
from mathutils import Euler, Matrix, Vector
from io_scene_fbx import parse_fbx  # lecteur FBX binaire fourni avec Blender


# ------------------------------------------------------------------ lecture d'un FBX (binaire ou texte)
def _s(b):
    return b.decode("utf-8", "replace").split("\x00")[0] if isinstance(b, bytes) else b


def _child(e, name):
    for c in e.elems:
        if c.id == name:
            return c
    return None


def _p70(e):
    p = _child(e, b"Properties70")
    out = {}
    if p is not None:
        for c in p.elems:
            if c.id == b"P":
                vals = list(c.props[4:])
                out[_s(c.props[0])] = vals[0] if len(vals) == 1 else vals
    return out


def _tris(P, I, UV, UVI, mapping, ref):
    tris, poly = [], []
    for k, idx in enumerate(I):
        last = idx < 0
        vi = ~idx if last else idx
        uv = None
        if UV is not None:
            key = k if mapping == "ByPolygonVertex" else vi
            ui = UVI[key] if (UVI is not None and ref != "Direct") else key
            uv = (UV[2 * ui], UV[2 * ui + 1])
        poly.append((P[vi], uv))
        if last:
            for t in range(1, len(poly) - 1):
                tris.append(((poly[0][0], poly[t][0], poly[t + 1][0]), (poly[0][1], poly[t][1], poly[t + 1][1])))
            poly = []
    return tris


def read_binary(path):
    root, version = parse_fbx.parse(path)
    cr = _child(root, b"Creator")
    gs = _p70(_child(root, b"GlobalSettings"))
    models, geoms = {}, {}
    for e in _child(root, b"Objects").elems:
        if e.id == b"Model":
            p = _p70(e)
            models[e.props[0]] = {"nom": _s(e.props[1]), "type": _s(e.props[2]), "T": p.get("Lcl Translation"),
                                  "R": p.get("Lcl Rotation"), "S": p.get("Lcl Scaling"), "Pre": p.get("PreRotation")}
        elif e.id == b"Geometry" and _s(e.props[2]) == "Mesh":
            V = list(_child(e, b"Vertices").props[0])
            I = list(_child(e, b"PolygonVertexIndex").props[0])
            uvl = _child(e, b"LayerElementUV")
            UV = UVI = mapping = ref = None
            if uvl is not None:
                UV = list(_child(uvl, b"UV").props[0])
                u = _child(uvl, b"UVIndex")
                UVI = list(u.props[0]) if u is not None else None
                mapping = _s(_child(uvl, b"MappingInformationType").props[0])
                ref = _s(_child(uvl, b"ReferenceInformationType").props[0])
            P = [tuple(V[k:k + 3]) for k in range(0, len(V), 3)]
            geoms[e.props[0]] = {"nom": _s(e.props[1]), "P": P, "tris": _tris(P, I, UV, UVI, mapping, ref)}
    conns = [(_s(c.props[0]), c.props[1], c.props[2]) for c in _child(root, b"Connections").elems]
    return {"createur": _s(cr.props[0]) if cr else "?", "global": gs, "models": models, "geoms": geoms, "conns": conns}


def _arr(txt, key, start, end):
    m = re.compile(r"\b" + key + r":\s*\*(\d+)\s*\{\s*a:\s*", re.S).search(txt, start, end)
    if not m:
        return None
    j = txt.index("}", m.end())
    return [float(x) for x in txt[m.end():j].replace("\n", "").split(",") if x.strip()]


def _p70_text(block):
    out = {}
    for m in re.finditer(r'P:\s*"([^"]+)",\s*"[^"]*",\s*"[^"]*",\s*"[^"]*",?([^\n]*)', block):
        vals = [v.strip() for v in m.group(2).split(",") if v.strip()]
        try:
            nums = [float(v) for v in vals]
        except ValueError:
            continue
        out[m.group(1)] = nums[0] if len(nums) == 1 else nums
    return out


def _block(txt, start):
    i = txt.index("{", start) + 1
    depth = 1
    while depth:
        c = txt[i]
        depth += 1 if c == "{" else -1 if c == "}" else 0
        i += 1
    return txt[start:i]


def read_text(path):
    txt = open(path, encoding="latin-1").read()
    m = re.search(r'Creator: "([^"]*)"', txt)
    gs = _p70_text(_block(txt, txt.index("GlobalSettings:")))
    models, geoms = {}, {}
    for m2 in re.finditer(r'Model:\s*(\d+),\s*"Model::([^"]*)",\s*"([^"]*)"\s*\{', txt):
        b = _block(txt, m2.start())
        p = _p70_text(b)
        models[int(m2.group(1))] = {"nom": m2.group(2), "type": m2.group(3), "T": p.get("Lcl Translation"),
                                    "R": p.get("Lcl Rotation"), "S": p.get("Lcl Scaling"), "Pre": p.get("PreRotation")}
    for m2 in re.finditer(r'Geometry:\s*(\d+),\s*"Geometry::([^"]*)",\s*"Mesh"\s*\{', txt):
        b = _block(txt, m2.start())
        V = _arr(b, "Vertices", 0, len(b))
        I = [int(x) for x in _arr(b, "PolygonVertexIndex", 0, len(b))]
        mu = re.search(r"LayerElementUV:\s*0\s*\{", b)
        UV = UVI = mapping = ref = None
        if mu:
            ub = _block(b, mu.start())
            UV = _arr(ub, "UV", 0, len(ub))
            ui = _arr(ub, "UVIndex", 0, len(ub))
            UVI = [int(x) for x in ui] if ui else None
            mapping = re.search(r'MappingInformationType:\s*"([^"]*)"', ub).group(1)
            ref = re.search(r'ReferenceInformationType:\s*"([^"]*)"', ub).group(1)
        P = [tuple(V[k:k + 3]) for k in range(0, len(V), 3)]
        geoms[int(m2.group(1))] = {"nom": m2.group(2), "P": P, "tris": _tris(P, I, UV, UVI, mapping, ref)}
    conns = [(c.group(1), int(c.group(2)), int(c.group(3))) for c in re.finditer(r'C:\s*"(\w+)",(\d+),(\d+)', txt)]
    return {"createur": m.group(1) if m else "?", "global": gs, "models": models, "geoms": geoms, "conns": conns}


def read_fbx(path):
    head = open(path, "rb").read(20)
    R = read_binary(path) if head.startswith(b"Kaydara FBX Binary") else read_text(path)
    parent = {a: b for k, a, b in R["conns"] if k == "OO" and a in R["models"] and b in R["models"]}
    for mid, m in R["models"].items():
        m["parent"] = parent.get(mid)
    for k, a, b in R["conns"]:
        if k == "OO" and a in R["geoms"] and b in R["models"]:
            R["geoms"][a]["objet"] = b
    return R


# ------------------------------------------------------------------ espace des nœuds (transformations des objets)
def _euler(deg):
    if deg is None:
        return Matrix.Identity(4)
    return Euler([math.radians(a) for a in deg], "XYZ").to_matrix().to_4x4()


def node_matrix(models, mid):
    """Comme Assimp (pivots et décalages nuls) : T . PreRotation . R . S, parents compris."""
    m = models[mid]
    M = Matrix.Translation(m["T"] or (0, 0, 0)) @ _euler(m["Pre"]) @ _euler(m["R"]) @ \
        Matrix.Diagonal(list(m["S"] or (1, 1, 1)) + [1])
    return node_matrix(models, m["parent"]) @ M if m.get("parent") is not None else M


def bbox(pts):
    return [[round(min(p[i] for p in pts), 4), round(max(p[i] for p in pts), 4)] for i in range(3)]


def centre(pts):
    return [round(sum(p[i] for p in pts) / len(pts), 4) for i in range(3)] if pts else None


def node_meshes(R):
    """Maillages dans l'espace des nœuds : nom -> {tris: [(3 points, 3 uv)], P}."""
    out = {}
    for g in R["geoms"].values():
        M = node_matrix(R["models"], g["objet"]) if "objet" in g else Matrix.Identity(4)
        nm = R["models"][g["objet"]]["nom"] if "objet" in g else g["nom"]
        f = lambda p: tuple(M @ Vector(p))  # noqa: E731
        out[nm] = {"P": [f(p) for p in g["P"]], "tris": [(tuple(f(p) for p in P3), U3) for P3, U3 in g["tris"]],
                   "brut": bbox(g["P"])}
    return out


def read_x(path):
    """.x texte : (sommets, faces, normales, faces des normales, uv). Premier « Mesh » hors des templates."""
    txt = open(path, encoding="latin-1").read()
    m = None
    for mm in re.finditer(r"\bMesh\s+\w*\s*\{", txt):
        if not txt[max(0, mm.start() - 10):mm.start()].strip().endswith("template"):
            m = mm; break
    body = txt[m.end():]
    num = r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"
    it = iter(re.findall(num, body))
    nv = int(next(it))
    verts = [tuple(float(next(it)) for _ in range(3)) for _ in range(nv)]
    faces = []
    for _ in range(int(next(it))):
        k = int(next(it))
        faces.append(tuple(int(next(it)) for _ in range(k)))
    normals = nfaces = uv = None
    mn = re.search(r"MeshNormals\s*\{", body)
    if mn:
        it = iter(re.findall(num, body[mn.end():]))
        normals = [tuple(float(next(it)) for _ in range(3)) for _ in range(int(next(it)))]
        nfaces = []
        for _ in range(int(next(it))):
            k = int(next(it))
            nfaces.append(tuple(int(next(it)) for _ in range(k)))
    mt = re.search(r"MeshTextureCoords\s*\w*\s*\{", body)
    if mt:
        it = iter(re.findall(num, body[mt.end():]))
        uv = [(float(next(it)), float(next(it))) for _ in range(int(next(it)))]
    return verts, faces, normals, nfaces, uv


def read_pzmesh(path):
    """Ancien format texte « # Project Zomboid Mesh » : (sommets, uv, triangles)."""
    L = [l.strip() for l in open(path, encoding="latin-1") if l.strip() and not l.startswith("#")]
    k = 2
    nel = int(L[k]); k += 1
    k += 1 + 2 * nel
    nv = int(L[k]); k += 1
    P, UV = [], []
    for _ in range(nv):
        P.append(tuple(float(x) for x in L[k].split(","))); k += 1
        k += 1
        UV.append(tuple(float(x) for x in L[k].split(","))); k += 1
    nf = int(L[k]); k += 1
    T = []
    for _ in range(nf):
        T.append(tuple(int(x) for x in L[k].split(","))); k += 1
    return P, UV, T
