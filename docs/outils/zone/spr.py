"""Bibliothèque de sprites PZ (Python standard) : index des .pack du jeu installé, découpe, réduction 2x -> 1x, cache.
sprite(nom) -> (w = 64, h = 128, [(x, y, r, g, b, a)]) : les pixels non transparents à l'échelle 1x (zoom 100 % du jeu).
Repris des outils de l'étude de la zone du crash (01/12/2026). Ne livre aucun fichier du jeu : il lit les .pack."""
import os, sys, struct, json, zlib, subprocess, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
# cache des pages décodées et des sprites (hors du dépôt) : KV_SPRITE_CACHE, sinon le dossier temporaire
CACHE = os.environ.get("KV_SPRITE_CACHE") or os.path.join(tempfile.gettempdir(), "kv_sprites")
os.makedirs(CACHE, exist_ok=True)
TP = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/Project Zomboid.app/Contents/Java/media/texturepacks")
PACKS = ["Tiles2x.floor.pack", "Tiles2x.pack", "B42ChunkCaching2x.floor.pack", "B42ChunkCaching2x.pack", "Overlays2x.pack", "JumboTrees2x.pack"]

def _index_pack(pk):
    path = os.path.join(TP, pk)
    f = open(path, "rb"); d = f.read(); f.close()
    p = 4
    def i32():
        nonlocal p; v = struct.unpack_from("<i", d, p)[0]; p += 4; return v
    def s():
        nonlocal p; n = i32(); v = d[p:p + n].decode("utf8", "replace"); p += n; return v
    assert d[:4] == b"PZPK"
    ver = i32(); npages = i32()
    out = {}
    for pi in range(npages):
        name = s(); n = i32(); alpha = i32()
        ents = []
        for _ in range(n):
            en = s(); vals = [i32() for _ in range(8)]
            ents.append((en, vals))
        ln = i32(); off = p; p += ln
        for en, v in ents:
            out.setdefault(en, [pk, pi, off, ln] + v)
    return out

_IDX = None
def index():
    global _IDX
    if _IDX is None:
        fn = os.path.join(CACHE, "index.json")
        if os.path.exists(fn):
            _IDX = json.load(open(fn))
        else:
            _IDX = {}
            for pk in PACKS:
                for k, v in _index_pack(pk).items():
                    _IDX.setdefault(k, v)
            json.dump(_IDX, open(fn, "w"))
    return _IDX

_PAGES = {}
def _page(pk, pi, off, ln):
    """Page décodée en RGBA brut via sips (TIFF non compressé) -> (w, h, bytes)."""
    key = "%s_%d" % (pk, pi)
    if key in _PAGES: return _PAGES[key]
    raw = os.path.join(CACHE, key + ".rgba")
    if not os.path.exists(raw):
        with open(os.path.join(TP, pk), "rb") as f:
            f.seek(off); png = f.read(ln)
        w, h, buf = decode_png(png)
        with open(raw, "wb") as g:
            g.write(struct.pack("<II", w, h)); g.write(buf)
    with open(raw, "rb") as g:
        w, h = struct.unpack("<II", g.read(8)); buf = g.read()
    _PAGES[key] = (w, h, buf)
    return _PAGES[key]

def decode_png(png):
    """PNG RGBA 8 bits (ou RGB/palette) -> (w, h, bytearray RGBA). Défiltrage en Python pur, ligne par ligne."""
    p = 8; idat = []; plte = None; trns = None
    while p < len(png):
        n, typ = struct.unpack(">I4s", png[p:p + 8]); body = png[p + 8:p + 8 + n]; p += 12 + n
        if typ == b"IHDR": w, h, depth, ctype, _, _, inter = struct.unpack(">IIBBBBB", body)
        elif typ == b"PLTE": plte = body
        elif typ == b"tRNS": trns = body
        elif typ == b"IDAT": idat.append(body)
        elif typ == b"IEND": break
    assert depth == 8 and inter == 0, (depth, inter)
    ch = {2: 3, 6: 4, 3: 1, 0: 1, 4: 2}[ctype]
    raw = zlib.decompress(b"".join(idat)); st = w * ch
    out = bytearray(w * h * 4); prev = bytearray(st); q = 0
    for y in range(h):
        f = raw[q]; line = bytearray(raw[q + 1:q + 1 + st]); q += 1 + st
        if f == 1:
            for i in range(ch, st): line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif f == 3:
            for i in range(st):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(st):
                if i >= ch: a = line[i - ch]; c = prev[i - ch]
                else: a = 0; c = 0
                b = prev[i]; pp = a + b - c
                pa = abs(pp - a); pb = abs(pp - b); pc = abs(pp - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        prev = line
        o = y * w * 4
        if ch == 4: out[o:o + w * 4] = line
        elif ch == 3:
            for x in range(w): out[o + 4 * x:o + 4 * x + 4] = bytes((line[3 * x], line[3 * x + 1], line[3 * x + 2], 255))
        elif ctype == 3:
            for x in range(w):
                i = line[x]; a = trns[i] if trns and i < len(trns) else 255
                out[o + 4 * x:o + 4 * x + 4] = bytes((plte[3 * i], plte[3 * i + 1], plte[3 * i + 2], a))
        else:
            raise ValueError("type PNG %d" % ctype)
    return w, h, out

_SPR = {}
def sprite2x(name):
    """Toile 2x (tw x th, en général 128 x 256) : bytearray RGBA."""
    idx = index()
    if name not in idx: return None
    pk, pi, off, ln, x, y, w, h, ox, oy, tw, th = idx[name]
    pw, ph, buf = _page(pk, pi, off, ln)
    cv = bytearray(tw * th * 4)
    for j in range(h):
        s = ((y + j) * pw + x) * 4
        d = ((oy + j) * tw + ox) * 4
        cv[d:d + w * 4] = buf[s:s + w * 4]
    return tw, th, cv

def sprite(name):
    """Toile 1x (tw/2 x th/2) en liste de pixels non transparents : (w, h, [(x, y, r, g, b, a)]) ; réduction 2x2 en
    alpha prémultiplié (comme le jeu au zoom 1x : filtrage linéaire)."""
    if name in _SPR: return _SPR[name]
    fn = os.path.join(CACHE, "s_" + name + ".json")
    if os.path.exists(fn):
        _SPR[name] = json.load(open(fn)); return _SPR[name]
    r = sprite2x(name)
    if r is None:
        _SPR[name] = None; return None
    tw, th, cv = r
    W, H = tw // 2, th // 2
    px = []
    for j in range(H):
        for i in range(W):
            R = G = B = A = 0
            for dj in (0, 1):
                for di in (0, 1):
                    k = ((2 * j + dj) * tw + 2 * i + di) * 4
                    a = cv[k + 3]
                    if a:
                        R += cv[k] * a; G += cv[k + 1] * a; B += cv[k + 2] * a; A += a
            if A:
                px.append((i, j, R // A, G // A, B // A, A // 4))
    res = (W, H, px)
    json.dump(res, open(fn, "w"))
    _SPR[name] = res
    return res
