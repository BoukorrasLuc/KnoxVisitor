"""(Copie de l'outil de la session du 2026-12-01.) Lecture seule d'un FBX (texte 7.x ou binaire) de véhicule vanilla : triangles, uv (couche 0), boîte.
    python3 -I -B fbx_txt.py <fichier.fbx>...   -> nombre de triangles, sommets, boîte, couches uv
    load(path) -> list of (name, P, UVc, T) : P sommets (repère du fichier), UVc uv par coin (u, v image : v=0 en haut),
                  T triangles = indices de coins (3 coins consécutifs) ; transformations Lcl ignorées (vanilla : identité)."""
import re, sys, os


def _arr(txt, key, start):
    m = re.compile(r"\b" + key + r":\s*\*(\d+)\s*\{\s*a:\s*", re.S).search(txt, start)
    if not m:
        return None, start
    n = int(m.group(1)); i = m.end(); j = txt.index("}", i)
    vals = [float(x) for x in txt[i:j].replace("\n", "").split(",") if x.strip()]
    assert len(vals) == n, (key, len(vals), n)
    return vals, j


def load_text(path):
    txt = open(path, encoding="latin-1").read()
    out = []
    for m in re.finditer(r'Geometry:\s*\d+,\s*"Geometry::([^"]*)",\s*"Mesh"\s*\{', txt):
        s = m.end()
        nxt = txt.find('Geometry:', s); end = nxt if nxt > 0 else len(txt)
        V, _ = _arr(txt, "Vertices", s)
        I, _ = _arr(txt, "PolygonVertexIndex", s)
        mu = re.compile(r"LayerElementUV:\s*0\s*\{").search(txt, s, end)
        UV = UVI = None
        if mu:
            UV, j = _arr(txt, "UV", mu.end())
            UVI, _ = _arr(txt, "UVIndex", mu.end())
        P = [tuple(V[k:k + 3]) for k in range(0, len(V), 3)]
        out.append(_tri(m.group(1), P, [int(x) for x in I], UV, [int(x) for x in UVI] if UVI else None))
    return out


def _tri(name, P, I, UV, UVI):
    Pc, UVc, T = [], [], []
    poly = []; corner = 0
    for k, idx in enumerate(I):
        last = idx < 0
        vi = ~idx if last else idx
        if UV is not None:
            ui = UVI[k] if UVI is not None else k
            uv = (UV[2 * ui], 1.0 - UV[2 * ui + 1])
        else:
            uv = (0.0, 0.0)
        poly.append((P[vi], uv))
        if last:
            for t in range(1, len(poly) - 1):
                for c in (poly[0], poly[t], poly[t + 1]):
                    Pc.append(c[0]); UVc.append(c[1])
                T.append((len(Pc) - 3, len(Pc) - 2, len(Pc) - 1))
            poly = []
    return (name, Pc, UVc, T)


def load_bin(path):
    from fbx_lecture import read_fbx, find, child
    nodes = read_fbx(path)
    out = []
    for g in find(nodes, "Geometry"):
        V = child(g, "Vertices")[1][0]; I = child(g, "PolygonVertexIndex")[1][0]
        P = [tuple(V[k:k + 3]) for k in range(0, len(V), 3)]
        luv = child(g, "LayerElementUV")
        UV = UVI = None
        if luv:
            UV = child(luv, "UV")[1][0]
            ui = child(luv, "UVIndex"); UVI = ui[1][0] if ui else None
        nm = g[1][1].decode("latin-1").split("\x00")[0] if isinstance(g[1][1], bytes) else str(g[1][1])
        out.append(_tri(nm, P, list(I), UV, list(UVI) if UVI else None))
    return out


def load(path):
    head = open(path, "rb").read(20)
    return load_bin(path) if head.startswith(b"Kaydara FBX Binary") else load_text(path)


def load_pzmesh(path):
    """Ancien format texte « # Project Zomboid Mesh » (media/models/*.txt) : sommets pos/normale/uv, puis faces."""
    L = [l.strip() for l in open(path, encoding="latin-1") if l.strip() and not l.startswith("#")]
    k = 0
    k += 2  # version, nom
    nel = int(L[k]); k += 1
    k += 1 + 2 * nel  # taille, (offset, type) x nel
    nv = int(L[k]); k += 1
    P, UV = [], []
    for i in range(nv):
        P.append(tuple(float(x) for x in L[k].split(","))); k += 1
        k += 1  # normale
        u, v = (float(x) for x in L[k].split(",")); UV.append((u, v)); k += 1
    nf = int(L[k]); k += 1
    Pc, UVc, T = [], [], []
    for i in range(nf):
        a, b, c = (int(x) for x in L[k].split(",")); k += 1
        for j in (a, b, c):
            Pc.append(P[j]); UVc.append(UV[j])
        T.append((len(Pc) - 3, len(Pc) - 2, len(Pc) - 1))
    return [("mesh", Pc, UVc, T)]


if __name__ == "__main__":
    for p in sys.argv[1:]:
        gs = load_pzmesh(p) if p.endswith(".txt") else load(p)
        nt = sum(len(g[3]) for g in gs)
        allp = [q for g in gs for q in g[1]]
        bb = [(min(q[i] for q in allp), max(q[i] for q in allp)) for i in range(3)]
        print("%-40s %5d triangles, %d géométries, boîte %s" % (os.path.basename(p), nt, len(gs),
              " ".join("%.1f..%.1f" % b for b in bb)))
