"""Lame du Visiteur (Knox Visitor 0.1.0) : fabrique les fichiers du mod pour la lame.

  - modèles 3D : variante V1 « Goutte » de make_alien_saber.py (même dossier), renommée KV_Blade (éteinte)
    et KV_BladeLit (allumée), texture commune KV_Blade.png. Géométrie et dépliage identiques aux fichiers choisis par
    le joueur (sabre_v1.x, sabre_v1_lit.x) : seuls les noms internes changent ;
  - texture : depuis le 2026-12-01, la V1 repeinte « dans l'esprit du jeu » (make_alien_saber.texture_style : alliage
    terne au lieu de la nacre blanche, cuivre oxydé, verre fumé, cristal éteint, grain et usure ; seule la lame
    allumée reste claire, vert pâle), mêmes 8 colonnes que sabre_v1.png ;
  - icône : rendue par icone_lame.py (même dossier) depuis le modèle allumé et cette texture, en pixel art (contour
    sombre de 1 px, alpha tout ou rien) ; elle remplace icone_v1.png de la page de choix ;
  - sons : ceux du Plasma Saber (dépôt KnoxVisitor-RaySaber, lus seulement), un peu plus aigus (x 1,12, environ deux
    demi-tons) ; les sons brefs reçoivent en plus un léger écho à l'octave (15 %), « verre et cristal » comme la
    poignée. Le bourdonnement reste pur (pas de battement : le joueur avait trouvé « bizarre » un bourdonnement qui
    ondulait) et boucle toujours sans raccord : il est ré-échantillonné en cercle.

Usage (Python standard seulement, depuis la racine du dépôt) :
  python3 -I -B docs/outils/lame/assets_lame.py <dossier media/sound du Plasma Saber> [dossier media]   tout
  python3 -I -B docs/outils/lame/assets_lame.py --visuels [dossier media]     modèles, texture et icône seulement
Le dossier media par défaut est mod/Contents/mods/KnoxVisitor/42/media. Les fichiers sont refaits octet pour octet.
"""
import importlib.util, math, os, struct, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
PITCH = 1.12            # tous les sons un peu plus aigus
OCTAVE_MIX = 0.15       # écho à l'octave des sons brefs

# son du Plasma Saber -> son de la lame (le bourdonnement à part : en boucle)
SOUNDS = {
    "PSB_Ignite": "KV_BladeIgnite",
    "PSB_Retract": "KV_BladeRetract",
    "PSB_Swing1": "KV_BladeSwing1",
    "PSB_Swing2": "KV_BladeSwing2",
    "PSB_Swing3": "KV_BladeSwing3",
    "PSB_Hit1": "KV_BladeHit1",
    "PSB_Hit2": "KV_BladeHit2",
    "PSB_HitHard": "KV_BladeHitHard",
    "PSB_Fizzle": "KV_BladeFizzle",
    "PSB_LowCell": "KV_BladeLow",
}
HUM = ("PSB_Hum", "KV_BladeHum")


def load_builder():
    spec = importlib.util.spec_from_file_location("make_alien_saber", os.path.join(HERE, "make_alien_saber.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def models(media):
    b = load_builder()
    out_x = os.path.join(media, "models_X", "KnoxVisitor")
    out_t = os.path.join(media, "textures", "KnoxVisitor")
    os.makedirs(out_x, exist_ok=True)
    os.makedirs(out_t, exist_ok=True)
    last = None
    for lit, name in ((False, "KV_Blade"), (True, "KV_BladeLit")):
        bl, emit = b.build("1", lit)
        N = b.normals(bl.V, bl.F)
        UV = b.compute_uv(bl, N)
        b.write_x(os.path.join(out_x, name + ".x"), bl.V, bl.F, N, UV, name, "KV_Blade")
        print(f"{name}.x : {len(bl.V)} sommets, {len(bl.F)} triangles, sortie de la lame y = {emit:.3f}")
        last = bl
    b.write_png(os.path.join(out_t, "KV_Blade.png"), b.texture_style(last))
    print("KV_Blade.png : texture 128 x 128 (style du jeu)")
    spec = importlib.util.spec_from_file_location("icone_lame", os.path.join(HERE, "icone_lame.py"))
    ic = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ic)
    b.write_png(os.path.join(media, "textures", "Item_KV_VisitorBlade.png"), ic.icon(b))
    print("Item_KV_VisitorBlade.png : icône 32 x 32")


def read_wav(path):
    w = wave.open(path, "rb")
    assert w.getnchannels() == 1 and w.getsampwidth() == 2, path
    rate, n = w.getframerate(), w.getnframes()
    data = struct.unpack("<%dh" % n, w.readframes(n))
    w.close()
    return rate, [s / 32768.0 for s in data]


def write_wav(path, rate, samples):
    w = wave.open(path, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes(struct.pack("<%dh" % len(samples), *[max(-32767, min(32767, int(round(s * 32767)))) for s in samples]))
    w.close()


def resample(x, ratio, cyclic=False):
    """Plus aigu de « ratio » (lecture plus rapide). cyclic : le signal est une boucle, il le reste."""
    n = len(x)
    m = int(round(n / ratio))
    step = n / m if cyclic else ratio
    out = []
    for i in range(m):
        p = i * step
        k = int(p)
        f = p - k
        a = x[k % n] if cyclic else (x[k] if k < n else 0.0)
        b = x[(k + 1) % n] if cyclic else (x[k + 1] if k + 1 < n else 0.0)
        out.append(a + (b - a) * f)
    return out


def peak(x):
    return max(abs(s) for s in x) or 1.0


def sounds(src, media):
    out = os.path.join(media, "sound")
    os.makedirs(out, exist_ok=True)
    for a, b in SOUNDS.items():
        rate, x = read_wav(os.path.join(src, a + ".wav"))
        main = resample(x, PITCH)
        octave = resample(x, PITCH * 2)
        y = [main[i] + (OCTAVE_MIX * octave[i] if i < len(octave) else 0.0) for i in range(len(main))]
        k = peak(x) / peak(y)                      # même crête que l'original
        y = [s * k for s in y]
        # fondu de 3 ms aux deux bouts (pas de clic)
        f = int(rate * 0.003)
        for i in range(min(f, len(y))):
            y[i] *= i / f
            y[-1 - i] *= i / f
        write_wav(os.path.join(out, b + ".wav"), rate, y)
        print(f"{b}.wav : {len(y) / rate:.3f} s")
    rate, x = read_wav(os.path.join(src, HUM[0] + ".wav"))
    y = resample(x, PITCH, cyclic=True)
    k = peak(x) / peak(y)
    y = [s * k for s in y]
    write_wav(os.path.join(out, HUM[1] + ".wav"), rate, y)
    jump = abs(y[0] - y[-1])
    print(f"{HUM[1]}.wav : {len(y) / rate:.3f} s en boucle, saut au raccord {jump:.4f}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    visuels = "--visuels" in sys.argv[1:]
    if not visuels and not args:
        sys.exit(__doc__)
    src = None if visuels else args.pop(0)
    media = args[0] if args else os.path.join("mod", "Contents", "mods", "KnoxVisitor", "42", "media")
    models(media)
    if src:
        sounds(src, media)


if __name__ == "__main__":
    main()
