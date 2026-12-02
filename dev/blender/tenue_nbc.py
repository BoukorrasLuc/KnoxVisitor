"""Knox Visitor 0.4.0 : la combinaison NBC de l'armée (tenue KV_HazmatArmy), sa texture et son icône.

  blender -b --factory-startup --python dev/blender/tenue_nbc.py

Choix du joueur du 02/12/2026 (page des tenues, variantes A + B + C : « tous les types de militaires ») : la
combinaison de protection jaune du jeu (HazmatSuit, maillage Bob_Hazmat / Kate_Hazmat) en caoutchouc kaki-olive de
l'armée. Le maillage du jeu est réutilisé par son nom (media/clothing/clothingItems/KV_HazmatSuitArmy.xml du mod) ;
seules la texture et l'icône sont à nous, repeintes à partir de celles du jeu (même dépliage uv, mêmes plis), comme
dans l'étude des tenues (rendus de la page de choix) :

  media/textures/Clothes/Hazmat/KV_HazmatSuitArmy.png   texture 256 x 256, d'après Clothes/Hazmat/Hazmat_Yellow.png
      jaune -> kaki-olive (luminance relative gardée : les plis restent), gants et bottes bleus -> caoutchouc noir,
      visière fumée, logo « risque biologique » effacé, poussière sur le bas, taches douces, grain ;
  media/textures/Item_KV_HazmatSuitArmy.png              icône 32 x 32, d'après Item_Hazmatsuit (UI2.pack du jeu),
      mêmes couleurs, sans grain (les icônes du jeu sont en aplats de pixels) ;
  dev/blender/tenue_nbc_infos.json                       mesures (saturation des couleurs, pixels repeints).

Python de Blender (numpy) ; fichiers du jeu lus en place, jamais copiés. Tirage aléatoire à graine fixe (7) : le
même fichier à chaque fois.
"""
import json, os, struct, tempfile
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MEDIA = os.path.join(ROOT, "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
GAME = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/ProjectZomboid/"
                          "Project Zomboid.app/Contents/Java/media")
SRC_TEX = os.path.join(GAME, "textures", "Clothes", "Hazmat", "Hazmat_Yellow.png")
SRC_PACK = os.path.join(GAME, "texturepacks", "UI2.pack")
SRC_ICON = "Item_Hazmatsuit"
OUT_TEX = os.path.join(MEDIA, "textures", "Clothes", "Hazmat", "KV_HazmatSuitArmy.png")
OUT_ICON = os.path.join(MEDIA, "textures", "Item_KV_HazmatSuitArmy.png")
OUT_INFO = os.path.join(HERE, "tenue_nbc_infos.json")

OLIVE = (90, 93, 66)         # caoutchouc kaki-olive : S 29 %
OLIVE_SOMBRE = (64, 66, 50)  # bords anticrénelés : S 24 %
NOIR_CAOUT = (46, 46, 42)    # gants et bottes de caoutchouc : S 9 %
VISIERE = (80, 86, 82)       # visière fumée : S 7 %
POUSSIERE = (112, 102, 80)   # poussière du site : S 29 %


# ------------------------------------------------------------------ images (numpy, ligne 0 = haut)
def load_np(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1].copy()
    bpy.data.images.remove(img)
    return a


def save_np(a, path):
    h, w = a.shape[:2]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32)[::-1].ravel())
    img.filepath_raw = path; img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return path


def hsv(a):
    mx = a.max(2); mn = a.min(2)
    s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, s, mx


def sat(c):
    return round(100 * (max(c) - min(c)) / max(c), 1)


# ------------------------------------------------------------------ texture de la combinaison
def texture():
    a = load_np(SRC_TEX)
    rgb = a[..., :3].copy()
    h, s, v = hsv(rgb)
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    yellow = (h > 40) & (h < 80) & (s > 0.35)
    blue = (h > 180) & (h < 250) & (s > 0.25)
    grey_visor = (s < 0.08) & (v > 0.55)
    ref_y = np.median(lum[yellow])
    ref_b = np.median(lum[blue])
    k = np.clip(lum / ref_y, 0.55, 1.25)[..., None]
    out = rgb.copy()
    out = np.where(yellow[..., None], np.array(OLIVE) / 255.0 * k, out)
    # bords anticrénelés jaune -> sombre : teinte olive aussi
    soft = (h > 35) & (h < 85) & (s > 0.15) & ~yellow
    out = np.where(soft[..., None], np.array(OLIVE_SOMBRE) / 255.0 * np.clip(lum / ref_y, 0.4, 1.1)[..., None], out)
    kb = np.clip(lum / ref_b, 0.6, 1.3)[..., None]
    out = np.where(blue[..., None], np.array(NOIR_CAOUT) / 255.0 * kb, out)
    out = np.where(grey_visor[..., None], np.array(VISIERE) / 255.0 * np.clip(lum / 0.67, 0.8, 1.15)[..., None], out)
    # logo « risque biologique » (poitrine, ~ x 124-146, y 90-112 de la texture) : remplacé par la couleur du tissu
    H, W = out.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W]
    logo = (xs >= 122) & (xs <= 148) & (ys >= 88) & (ys <= 114) & ~yellow
    med = np.median(out[(xs >= 110) & (xs <= 160) & (ys >= 80) & (ys <= 125) & yellow], 0)
    out[logo] = med
    # crasse : poussière sur le bas (jambes : bas de la texture), taches, grain
    rng = np.random.RandomState(7)
    low = np.clip((ys / H - 0.62) / 0.38, 0, 1)
    blot = np.kron(rng.rand(H // 16 + 1, W // 16 + 1), np.ones((16, 16)))[:H, :W]
    for sh in (8, 4, 2):          # flou par décalages : taches douces de 1/32 à 1/8 de l'image
        blot = (blot + np.roll(blot, sh, 0) + np.roll(blot, sh, 1) + np.roll(np.roll(blot, sh, 0), sh, 1)) / 4
    blot = (blot - blot.min()) / max(1e-6, blot.max() - blot.min())
    dk = np.clip(low * 0.55 + (blot - 0.6) * 0.8, 0, 0.6)[..., None] * (yellow | soft)[..., None]
    out = out * (1 - dk) + np.array(POUSSIERE) / 255.0 * dk
    out = out + rng.normal(0, 4.5 / 255.0, out.shape)
    save_np(np.concatenate([np.clip(out, 0, 1), a[..., 3:4]], 2), OUT_TEX)
    return {"taille": "%d x %d" % (W, H), "pixels_repeints_%": round(100 * float((yellow | soft | blue).mean()), 1)}


# ------------------------------------------------------------------ icône
def read_pack(path):
    """Pages d'un .pack du jeu (PZPK) : (nom, [(sprite, [x, y, w, h, ox, oy, largeur, hauteur])], png)."""
    d = open(path, "rb").read(); p = 4
    def i32():
        nonlocal p; v = struct.unpack_from("<i", d, p)[0]; p += 4; return v
    def s():
        nonlocal p; n = i32(); v = d[p:p + n].decode("utf8", "replace"); p += n; return v
    assert d[:4] == b"PZPK"
    i32(); npages = i32(); pages = []
    for _ in range(npages):
        name = s(); n = i32(); i32()
        ents = [(s(), [i32() for _ in range(8)]) for _ in range(n)]
        ln = i32(); png = d[p:p + ln]; p += ln
        pages.append((name, ents, png))
    return pages


def icon():
    for _name, ents, png in read_pack(SRC_PACK):
        for en, v in ents:
            if en == SRC_ICON:
                tmp = os.path.join(tempfile.mkdtemp(), "page.png")
                open(tmp, "wb").write(png)
                page = load_np(tmp)
                x, y, w, h, ox, oy, fw, fh = v
                a = np.zeros((fh, fw, 4), np.float32)
                a[oy:oy + h, ox:ox + w] = page[y:y + h, x:x + w]
                break
        else:
            continue
        break
    else:
        raise SystemExit("icône %s introuvable dans %s" % (SRC_ICON, SRC_PACK))
    rgb = a[..., :3].copy()
    h, s, v = hsv(rgb)
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    op = a[..., 3] > 0.5
    yellow = op & (h > 35) & (h < 80) & (s > 0.3) & (v > 0.35)
    blue = op & (h > 180) & (h < 250) & (s > 0.2) & (v > 0.25)
    visor = op & (s < 0.3) & (v > 0.6) & ~yellow
    outline = op & (v <= 0.35) & ~blue                 # contour brun foncé du jeu (51, 46, 22)
    soft = op & (h > 25) & (h < 85) & (s > 0.15) & ~yellow & ~visor & ~outline
    ref_y = np.median(lum[yellow])
    ref_b = np.median(lum[blue]) if blue.any() else 1.0
    ref_o = np.median(lum[outline]) if outline.any() else 0.13
    body = np.array(OLIVE) / 255.0 * 1.12              # une icône est vue petite : un peu plus claire que la texture
    out = rgb.copy()
    out = np.where(yellow[..., None], body * np.clip(lum / ref_y, 0.55, 1.25)[..., None], out)
    out = np.where(soft[..., None], np.array(OLIVE_SOMBRE) / 255.0 * np.clip(lum / ref_y * 1.2, 0.5, 1.1)[..., None], out)
    out = np.where(outline[..., None], np.array(OLIVE_SOMBRE) / 255.0 * np.clip(0.62 * lum / ref_o, 0.45, 0.8)[..., None], out)
    out = np.where(blue[..., None], np.array(NOIR_CAOUT) / 255.0 * np.clip(lum / ref_b, 0.6, 1.3)[..., None], out)
    out = np.where(visor[..., None], np.array(VISIERE) / 255.0 * np.clip(1.35 * lum / 0.8, 1.1, 1.5)[..., None], out)
    save_np(np.concatenate([np.clip(out, 0, 1), a[..., 3:4]], 2), OUT_ICON)
    return {"taille": "%d x %d" % (fw, fh), "pixels_opaques": int(op.sum()),
            "pixels_repeints": int((yellow | soft | blue | visor | outline).sum())}


def main():
    info = {"texture": texture(), "icone": icon(),
            "saturation_%": {"olive": sat(OLIVE), "olive_sombre": sat(OLIVE_SOMBRE), "noir_caoutchouc": sat(NOIR_CAOUT),
                             "visiere": sat(VISIERE), "poussiere": sat(POUSSIERE)},
            "sources": {"texture": "media/textures/Clothes/Hazmat/Hazmat_Yellow.png (jeu 42.22.2)",
                        "icone": "Item_Hazmatsuit (media/texturepacks/UI2.pack, jeu 42.22.2)"}}
    json.dump(info, open(OUT_INFO, "w"), indent=1, ensure_ascii=False)
    print("tenue_nbc :", json.dumps(info, ensure_ascii=False))


main()
