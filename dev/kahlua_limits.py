#!/usr/bin/env python3
"""Contrôle des limites du compilateur Kahlua (Project Zomboid B42) sur les fichiers Lua d'un mod.

Pourquoi : en mode debug (Core.debug), Kahlua range la ligne de chaque variable locale dans
FuncState.actvarline, un tableau de 200 cases indexé par le numéro d'enregistrement de la locale
(LexState.new_localvar -> registerlocalvar = FuncState.nlocvars). Ce numéro compte TOUTES les locales
déclarées dans la fonction depuis son début, pas seulement celles actives. Une fonction (ou le corps
d'un fichier) qui déclare plus de 200 locales au total plante donc au chargement, en mode debug
seulement :
    java.lang.ArrayIndexOutOfBoundsException: Index 200 out of bounds for length 200
    at LexState.new_localvar
Le vrai Lua (5.1 à 5.5) n'a pas ce défaut : un banc hors jeu ne le voit pas.

Ce qui compte comme locale chez Kahlua (LexState de projectzomboid.jar, 42.22.2) :
  - chaque paramètre, et « self » pour une méthode « function T:m() » ;
  - chaque nom de « local a, b, c » et chaque « local function » ;
  - « for i = a, b » : 3 cachées ((for index), (for limit), (for step)) + i = 4 ;
  - « for k, v in … » : 3 cachées ((for generator), (for state), (for control)) + k, v.
Les fonctions imbriquées ont leur propre compte.

Méthode : luac 5.5 (-p -l -l) liste les locales de chaque fonction. Lua 5.5 ne met que 2 cachées
dans une boucle numérique : on ajoute 1 par boucle numérique (suite de 2 « (for state) » suivie
d'une variable), ce qui donne le compte exact de Kahlua.

Usage : python3 -I kahlua_limits.py <dossier du mod ou fichiers .lua> [--seuil N]
Sortie : une ligne par fonction au-dessus du seuil d'alerte (180 par défaut) ; code 1 si une
fonction atteint 201 locales (plantage), 0 sinon.
"""
import os
import re
import shutil
import subprocess
import sys

LIMITE = 200  # taille de FuncState.actvarline : 200 locales au plus, la 201e plante

HEAD = re.compile(r"^(main|function) <(.+?):(\d+),(\d+)> ")
LOCALS = re.compile(r"^locals \((\d+)\) for ")
ENTRY = re.compile(r"^\t(\d+)\t(.+?)\t(\d+)\t(\d+)$")


def luac():
    for name in ("luac5.5", "luac"):
        path = shutil.which(name)
        if path:
            return path
    sys.exit("luac 5.5 introuvable (brew install lua)")


def scan(path, luac_bin):
    """Retourne [(ligne_debut, ligne_fin, compte_kahlua)] pour chaque fonction du fichier."""
    out = subprocess.run([luac_bin, "-p", "-l", "-l", path], capture_output=True, text=True)
    if out.returncode != 0:
        return None, out.stderr.strip()
    result = []
    head = None
    names = None
    for line in out.stdout.splitlines():
        m = HEAD.match(line)
        if m:
            head = (m.group(1), int(m.group(3)), int(m.group(4)))
            continue
        m = LOCALS.match(line)
        if m:
            names = []
            continue
        if names is not None:
            e = ENTRY.match(line)
            if e:
                names.append(e.group(2))
                continue
            # fin de la liste des locales : compter comme Kahlua
            count = len(names)
            i = 0
            while i < len(names):
                if names[i] == "(for state)":
                    j = i
                    while j < len(names) and names[j] == "(for state)":
                        j += 1
                    if j - i == 2:
                        count += 1  # boucle numérique : Kahlua a 3 cachées, Lua 5.5 en a 2
                    i = j
                else:
                    i += 1
            result.append((head, count))
            names = None
    return result, None


def lua_files(args):
    for a in args:
        if os.path.isdir(a):
            for root, _, files in os.walk(a):
                for f in sorted(files):
                    if f.endswith(".lua"):
                        yield os.path.join(root, f)
        elif a.endswith(".lua"):
            yield a


def main():
    argv = sys.argv[1:]
    seuil = 180
    if "--seuil" in argv:
        k = argv.index("--seuil")
        seuil = int(argv[k + 1])
        del argv[k:k + 2]
    if not argv:
        sys.exit(__doc__)
    luac_bin = luac()
    worst = 0
    bad = 0
    files = 0
    for path in lua_files(argv):
        files += 1
        res, err = scan(path, luac_bin)
        if res is None:
            print(f"?  {path} : luac refuse le fichier ({err})")
            continue
        for (kind, l1, l2), count in res:
            worst = max(worst, count)
            if count >= seuil:
                mark = "❌" if count > LIMITE else "⚠️ "
                where = "corps du fichier" if kind == "main" else f"fonction lignes {l1}-{l2}"
                print(f"{mark} {path} : {where} : {count} locales (limite Kahlua {LIMITE})")
                if count > LIMITE:
                    bad += 1
    print(f"{files} fichier(s), pire fonction : {worst} locales, {bad} au-dessus de {LIMITE}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
