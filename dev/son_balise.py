#!/usr/bin/env python3
"""Knox Visitor 0.5.0 : le bip de la balise de détresse (media/sound/KV_BeaconBeep.wav), par synthèse.

Un bip court de radio : 0,16 s, sinus à 1 300 Hz avec un peu de sa quinte, montée et descente douces (8 ms), un léger
souffle de fond comme un récepteur, mono 16 bits à 44 100 Hz (le format des autres sons du mod). Souffle tiré par un
générateur fixe : le fichier est le même à chaque lancement. Aucun son de tiers.

    python3 -I -B dev/son_balise.py [--verifier]

--verifier : ne réécrit rien, compare au fichier du mod (sortie 1 s'il diffère).
"""
import math, os, struct, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "mod", "Contents", "mods", "KnoxVisitor", "42", "media", "sound", "KV_BeaconBeep.wav")
RATE = 44100
DUR = 0.16
FREQ = 1300.0
FADE = 0.008
HISS = 0.025


def samples():
    n = int(RATE * DUR)
    seed = 243
    out = []
    for i in range(n):
        t = i / RATE
        env = min(1.0, t / FADE, (DUR - t) / FADE)
        tone = 0.80 * math.sin(2 * math.pi * FREQ * t) + 0.15 * math.sin(2 * math.pi * FREQ * 1.5 * t)
        seed = (seed * 1103515245 + 12345) % 2147483648
        hiss = (seed / 2147483648.0 - 0.5) * 2 * HISS
        v = max(-1.0, min(1.0, 0.7 * env * tone + hiss))
        out.append(int(round(v * 32767)))
    return out


def wav_bytes():
    data = b"".join(struct.pack("<h", s) for s in samples())
    return data


def main():
    data = wav_bytes()
    if "--verifier" in sys.argv[1:]:
        w = wave.open(OUT, "rb")
        same = (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, RATE) and w.readframes(w.getnframes()) == data
        w.close()
        print("bip de la balise : %s" % ("à jour" if same else "DIFFÉRENT : relancer dev/son_balise.py"))
        sys.exit(0 if same else 1)
    w = wave.open(OUT, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(data)
    w.close()
    print("écrit %s (%d échantillons, %.2f s)" % (os.path.relpath(OUT), len(data) // 2, DUR))


if __name__ == "__main__":
    main()
