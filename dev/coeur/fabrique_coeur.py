#!/usr/bin/env python3
"""Knox Visitor 0.1, lot « coeur » : fabrique les fichiers du Coeur du Visiteur (V1 « L'Orbe ») dans le mod.
Python standard seulement.

    python3 -I -B dev/coeur/fabrique_coeur.py [--verifier=<dossier contenant coeur_v1.x et tex_coeur_v1.png>]

Écrit (chemins sous mod/Contents/mods/KnoxVisitor/42/media/) :
  - models_X/KnoxVisitor/KV_Core.x        le modèle de l'Orbe, dans le repère des .x du jeu (+X ouest, +Y haut,
                                           +Z sud ; 1 unité = 1 case = 1 m ; origine au sol, au centre de la case) ;
  - textures/KnoxVisitor/KV_Core.png      sa texture 256 x 256, dans l'esprit du jeu (make_energie.texture_style :
                                           métal terne, cuivre oxydé, verre fumé, même dépliage que la page) ;
  - textures/KnoxVisitor/KV_CoreTile.png  l'image 2D de la tuile (128 x 256, cadre d'une tuile du jeu en 2x), vue
                                           seulement si le modèle 3D ne s'affiche pas ;
  - textures/Item_KV_VisitorCore.png      l'icône 32 x 32 ;
  - sound/KV_Core{Loop,Starting,Stopping,FailedToStart,Backfire}.wav  le bourdonnement doux (synthèse).

Étapes :
1. Construit l'Orbe avec make_energie.py (copie du constructeur choisi par le joueur, « coeur 1 »). Avec
   --verifier, contrôle que le .x et la texture sont identiques, octet pour octet, à ceux de la page de choix.
2. Tourne l'objet d'un quart de tour, comme la soucoupe (dev/soucoupe/decoupe_soucoupe.py sur la branche
   v0.1/soucoupe) : les rendus choisis sont vus du sud-ouest, la caméra du jeu regarde du sud-est. Puis miroir en X
   (repère .x du jeu : +X = ouest) et ordre des sommets inversé. Fichier (x, y, z) -> .x du jeu (-z, y, -x).
3. Images : icône et tuile par rendus_energie.py (même moteur que la page de choix), avec la texture du style du
   jeu et sans matière lumineuse (pas de halo : un modèle du jeu n'émet pas de lumière). La tuile est dessinée à
   l'échelle d'une tuile 2x : losange du sol de 128 x 64 px en bas du cadre (centre de la case en (64, 224)),
   90,5 px par mètre en largeur, 78,4 px par mètre en hauteur (un étage = 192 px).
4. Sons : 44 100 Hz, 16 bits, mono. La boucle dure un nombre entier de périodes de chaque composante (raccord
   sans clic). Le volume final est réglé dans media/scripts/KnoxVisitor/KV_VisitorCore.txt (très bas).
"""
import math, os, struct, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MEDIA = os.path.join(ROOT, "mod", "Contents", "mods", "KnoxVisitor", "42", "media")
sys.path.insert(0, HERE)

import make_energie as ME  # noqa: E402
import rendus_energie as RE  # noqa: E402
from rendu3d import write_png  # noqa: E402
from scene import world_light  # noqa: E402

RATE = 44100
ICON_OUTLINE = (36, 31, 26, 255)   # contour de l'icône : brun-gris très foncé, comme les icônes du jeu


def build():
    title, mf, fn = ME.VARIANTS[("coeur", "1")]
    b = ME.Builder(mf("1"))
    fn(b)
    N = ME.normals(b.V, b.F)
    UV = ME.compute_uv(b, N)
    return b, N, UV


def to_game(p):
    """Fichier du constructeur (X est, Y haut, Z sud ; vu du sud-ouest) -> .x du jeu (+X ouest, +Y haut, +Z sud),
    après le quart de tour de la soucoupe (monde = (z, y, -x)) et le miroir (x -> -x)."""
    x, y, z = p
    return (-z, y, -x)


def write_model(b, N, UV, out_x):
    V = [to_game(p) for p in b.V]
    NN = [to_game(n) for n in N]
    F = [(a, c, bb) for a, bb, c in b.F]          # miroir : ordre inversé
    ME.write_x(out_x, V, F, NN, UV, "KV_Core", "KV_Core")
    # même convention que les .x de la soucoupe : pas de « -0.000000 »
    with open(out_x, encoding="latin-1") as f:
        data = f.read().replace("-0.000000", "0.000000")
    with open(out_x, "w", newline="\n") as f:
        f.write(data)
    return V, F


def render_tile(tmp, tex=None, glow=True):
    RE.D = tmp
    m = RE.load("coeur", "1", tex=tex, glow=glow)
    view = RE.iso_view(225.0, 30.0)
    Lw = world_light(view)
    scale = 64.0 * math.sqrt(2.0)                  # 128 px pour la diagonale d'une case (racine de 2 m)
    center = (0.0, -96.0 / scale, 0.0)             # origine du sol -> pixel (64, 224)
    img, _ = RE.render_world([m], view, 128, 256, scale, center, Lw, ss=3, ground=False, shadow=False)
    return img


def tone(freqs, seconds, env, amp):
    n = int(RATE * seconds)
    out = []
    for i in range(n):
        t = i / RATE
        s = 0.0
        for f, a, ph in freqs:
            s += a * math.sin(2 * math.pi * f * t + ph)
        out.append(s * env(t, seconds) * amp)
    return out


def write_wav(path, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    k = min(1.0, 0.9 / peak)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * k)) * 32767)) for s in samples))


def sounds(out_dir):
    # boucle de 2 s : 60, 120, 180, 240 Hz et un battement lent à 0,5 Hz (entiers de périodes sur 2 s)
    loop = tone([(60, 0.55, 0.0), (120, 0.30, 0.7), (180, 0.10, 1.9), (240, 0.06, 0.3), (330, 0.03, 2.2)], 2.0,
                lambda t, d: 0.82 + 0.18 * math.sin(2 * math.pi * 0.5 * t), 0.6)
    write_wav(os.path.join(out_dir, "KV_CoreLoop.wav"), loop)

    def rise(t, d):
        return min(1.0, t / 0.08) * (0.25 + 0.75 * t / d)
    start = []
    n = int(RATE * 1.2)
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = 30 + 30 * (t / 1.2)                      # monte de 30 à 60 Hz
        ph += 2 * math.pi * f / RATE
        start.append((0.6 * math.sin(ph) + 0.3 * math.sin(2 * ph) + 0.08 * math.sin(5.5 * ph)) * rise(t, 1.2) * 0.6)
    write_wav(os.path.join(out_dir, "KV_CoreStarting.wav"), start)
    stop = []
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = 60 - 35 * (t / 1.2)                      # descend de 60 à 25 Hz
        ph += 2 * math.pi * f / RATE
        stop.append((0.6 * math.sin(ph) + 0.3 * math.sin(2 * ph)) * (1.0 - t / 1.2) * 0.6)
    write_wav(os.path.join(out_dir, "KV_CoreStopping.wav"), stop)
    fail = tone([(90, 0.6, 0.0), (135, 0.3, 0.4)], 0.5, lambda t, d: math.exp(-6 * t) * min(1.0, t / 0.01), 0.5)
    write_wav(os.path.join(out_dir, "KV_CoreFailedToStart.wav"), fail)
    pop = tone([(70, 0.7, 0.0), (210, 0.2, 0.0)], 0.4, lambda t, d: math.exp(-12 * t) * min(1.0, t / 0.005), 0.5)
    write_wav(os.path.join(out_dir, "KV_CoreBackfire.wav"), pop)


def main():
    verify = None
    for a in sys.argv[1:]:
        if a.startswith("--verifier="):
            verify = a.split("=", 1)[1]
    b, N, UV = build()
    with tempfile.TemporaryDirectory() as tmp:
        ME.write_x(os.path.join(tmp, "coeur_v1.x"), b.V, b.F, N, UV, "coeur_v1", "tex_coeur_v1")
        ME.write_png(os.path.join(tmp, "tex_coeur_v1.png"), ME.texture(b))
        if verify:
            for name in ("coeur_v1.x", "tex_coeur_v1.png"):
                with open(os.path.join(tmp, name), "rb") as f1, open(os.path.join(verify, name), "rb") as f2:
                    same = f1.read() == f2.read()
                print("contrôle %s : %s" % (name, "identique" if same else "DIFFÉRENT"))
                if not same:
                    sys.exit(1)
        os.makedirs(os.path.join(MEDIA, "models_X", "KnoxVisitor"), exist_ok=True)
        os.makedirs(os.path.join(MEDIA, "textures", "KnoxVisitor"), exist_ok=True)
        os.makedirs(os.path.join(MEDIA, "sound"), exist_ok=True)
        V, F = write_model(b, N, UV, os.path.join(MEDIA, "models_X", "KnoxVisitor", "KV_Core.x"))
        # texture du mod : l'Orbe dans l'esprit du jeu (même dépliage que la page de choix)
        tex_style = os.path.join(tmp, "tex_coeur_v1_style.png")
        ME.write_png(tex_style, ME.texture_style(b))
        ME.write_png(os.path.join(MEDIA, "textures", "KnoxVisitor", "KV_Core.png"), ME.texture_style(b))
        RE.D = tmp
        write_png(os.path.join(MEDIA, "textures", "Item_KV_VisitorCore.png"),
                  RE.icon_img("coeur", "1", tex=tex_style, glow=False, outline=ICON_OUTLINE, gain=1.12, hg=0.12))
        write_png(os.path.join(MEDIA, "textures", "KnoxVisitor", "KV_CoreTile.png"), render_tile(tmp, tex_style, glow=False))
    sounds(os.path.join(MEDIA, "sound"))
    xs = [p[0] for p in V]; ys = [p[1] for p in V]; zs = [p[2] for p in V]
    print("KV_Core.x : %d sommets, %d triangles ; x %+.3f..%+.3f  y %+.3f..%+.3f  z %+.3f..%+.3f"
          % (len(V), len(F), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))


if __name__ == "__main__":
    main()
