"""Les virages du convoi (0.5.0) : deux preuves par le calcul, en Python standard.

    python3 -I -B dev/convoi/virages.py

1. Ce que mesure l'angle de « roulis » limité à ±3° de l'attelage. Le jeu pose Bullet.add6DofConstraint
   (BaseVehicle.addPointConstraint @216-284 ; libPZBullet contient btGeneric6DofConstraint). Bullet décompose la
   rotation relative par matrixToEulerXYZ, avec btGetMatrixElem(m, i) = m[i % 3][i / 3]
   (btGeneric6DofConstraint.cpp de bullet3, calculateAngleInfo). On rejoue cette décomposition : l'angle limité vaut
   roulis du tracteur - roulis de la remorque / cos(lacet) + tangage du tracteur x tan(lacet) ; le tangage de la
   remorque n'y entre pas.
2. Où est le centre de masse du moteur physique. VehicleScript.toBullet n'envoie centerOfMassOffset que comme centre
   d'une boîte : avec nos boîtes, le centre de masse est l'origine du véhicule. On compare les pentes et hauteurs
   relevées dans les journaux du joueur du 03/12/2026 (lignes « convoy near » / « convoy enter », angles = écart à
   ±180° de getAngleX / getAngleZ, origine = debugZ x 2,449) au calcul statique (ressorts égaux de raideur
   suspensionStiffness x masse en jeu, 4 roues physiques) pour les deux hypothèses : centre de masse à l'origine, ou
   à centerOfMassOffset.
3. Le col dessiné contre l'arrière de la cabine (modèles, pas la physique) : la plaque du col de cygne
   (dev/blender/convoi_remorque.py, « col de cygne ») et les pièces dessinées derrière la cabine
   (dev/blender/convoi_tracteur.py : cabine, coffres, support et roue de secours, échappement), en boîtes, pivot sur
   la sellette dessinée, lacet de 0 à 90° des deux côtés.
"""
import math

G = 9.8


# ------------------------------------------------------------------ 1. l'angle limité de l'attelage
def _r(axis, d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
            "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _t(a):
    return [[a[j][i] for j in range(3)] for i in range(3)]


def _elem(m, i):          # btGetMatrixElem
    return m[i % 3][i // 3]


def bullet_angles(rot_a, rot_b):
    """btGeneric6DofConstraint::calculateAngleInfo : matrixToEulerXYZ(A^-1 B), en degrés (x, y, z)."""
    m = _mm(_t(rot_a), rot_b)
    return (math.degrees(math.atan2(-_elem(m, 5), _elem(m, 8))), math.degrees(math.asin(_elem(m, 2))),
            math.degrees(math.atan2(-_elem(m, 1), _elem(m, 0))))


def angles_attelage():
    print("1. Angle limité à ±3° (troisième angle de Bullet) pour 1° de chaque mouvement, selon le lacet :")
    eye = _r("x", 0)
    for yaw in (0, 30, 60, 75, 85):
        y = _r("y", yaw)
        pitch_b = bullet_angles(eye, _mm(y, _r("x", 1)))[2]
        roll_b = bullet_angles(eye, _mm(y, _r("z", 1)))[2]
        roll_a = bullet_angles(_r("z", 1), y)[2]
        pitch_a = bullet_angles(_r("x", 1), y)[2]
        print("   lacet %2d° : tangage remorque %+.2f ; roulis remorque %+.2f (1/cos %.2f) ; roulis tracteur %+.2f ; "
              "tangage tracteur %+.2f (tan %.2f)" % (yaw, pitch_b, roll_b, 1 / math.cos(math.radians(yaw)), roll_a,
                                                    pitch_a, math.tan(math.radians(yaw))))


# ------------------------------------------------------------------ 2. le centre de masse
TRACTOR_WHEELS = [(0.80, 2.15), (-0.80, 2.15), (0.70, -1.35), (-0.70, -2.42)]     # (x, z) de KV_Convoy.txt
TRAILER_WHEELS = [(0.72, -5.10), (-0.72, -5.10), (0.72, -5.68), (-0.72, -6.26)]
TRACTOR_KG, TRAILER_KG = 1452, 468          # masses en jeu (journal : « mass 1452.00 », « towing mass 468.00 »)
TRACTOR_K, TRAILER_K = 60.0, 45.0           # suspensionStiffness
FIFTH_Z, KINGPIN_Z = -1.70, 3.30
TRACTOR_REST_H = 0.46 - (0.36 - 0.40)       # rayon - (roue.y + model.y) : origine au repos des ressorts
TRAILER_REST_H = 0.27 - 0.17
TRAILER_PIVOT_ABOVE_ORIGIN = 1.02           # pivot de la remorque au moment des journaux (0.4.0)
TRACTOR_PIVOT_ABOVE_ORIGIN = 0.62           # 1,02 + décalage du modèle -0,40
# relevés (DebugLog du 03/12/2026, 16:33 à 19:11) : écart à 180° de getAngleX, getAngleZ ; debugZ
LOG = {"tracteur seul": (0.08, 0.03, 0.18705 * 2.44949), "tracteur attelé": (0.29, 0.10, 0.18339 * 2.44949),
       "remorque attelée (tangage)": (0.25, None, None)}


def _solve3(a, b):
    m = [row[:] + [v] for row, v in zip(a, b)]
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(3):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][3] / m[i][i] for i in range(3)]


def _springs(wheels, k, loads):
    """Ressorts égaux k : enfoncement h + a z + b x ; renvoie h, pente a (rad), roulis b (rad)."""
    a = [[0.0] * 3 for _ in range(3)]
    rhs = [0.0] * 3
    for x, z in wheels:
        v = (1.0, z, x)
        for i in range(3):
            for j in range(3):
                a[i][j] += k * v[i] * v[j]
    for f, x, z in loads:
        v = (1.0, z, x)
        for i in range(3):
            rhs[i] += f * v[i]
    return _solve3(a, rhs)


def poses(com_tractor_z, com_trailer_z):
    w = TRAILER_KG * G
    d = [KINGPIN_Z - z for _, z in TRAILER_WHEELS]
    c = w * (KINGPIN_Z - com_trailer_z) / sum(v * v for v in d)
    pivot = w - c * sum(d)
    ka = TRACTOR_K * TRACTOR_KG
    alone = _springs(TRACTOR_WHEELS, ka, [(TRACTOR_KG * G, 0.0, com_tractor_z)])
    hitched = _springs(TRACTOR_WHEELS, ka, [(TRACTOR_KG * G, 0.0, com_tractor_z), (pivot, 0.0, FIFTH_Z)])
    # remorque attelée : son avant au pivot, son arrière sur ses ressorts (enfoncement moyen des roues)
    h, a, _ = hitched
    pivot_h = TRACTOR_REST_H - (h + a * FIFTH_Z) + TRACTOR_PIVOT_ABOVE_ORIGIN
    sink = sum(c * v for v in d) / len(d) / (TRAILER_K * TRAILER_KG)
    wz = sum(z for _, z in TRAILER_WHEELS) / len(TRAILER_WHEELS)
    trailer_pitch = math.degrees(math.atan(((TRAILER_REST_H - sink) - (pivot_h - TRAILER_PIVOT_ABOVE_ORIGIN))
                                           / (KINGPIN_Z - wz)))
    return {"tracteur seul": (abs(math.degrees(alone[1])), abs(math.degrees(alone[2])), TRACTOR_REST_H - alone[0]),
            "tracteur attelé": (abs(math.degrees(a)), abs(math.degrees(hitched[2])), TRACTOR_REST_H - h),
            "remorque attelée (tangage)": (abs(trailer_pitch), None, None), "pivot": pivot}


def centre_de_masse():
    print("2. Journaux du 03/12/2026 contre le calcul (pente °, roulis °, hauteur de l'origine) :")
    hyp = (("centre de masse à l'origine", 0.0, 0.0), ("centre de masse à centerOfMassOffset", 0.075, -2.57))
    res = [(n, poses(a, b)) for n, a, b in hyp]
    for key, logged in LOG.items():
        fmt = lambda t: " ".join("-" if v is None else ("%.3f" % v) for v in t)
        print("   %-27s journal %-17s | %s" % (key, fmt(logged), " | ".join("%s %s" % (n.split(" à ")[1], fmt(r[key]))
                                                                             for n, r in res)))
    for n, r in res:
        print("   %s : charge du pivot %.0f N (%.0f %% de la remorque)" % (n, r["pivot"], 100 * r["pivot"] / (TRAILER_KG * G)))


# ------------------------------------------------------------------ 3. le col dessiné et l'arrière de la cabine
def _mv(a, v):
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def _gap(c1, r1, e1, c2, r2, e2):
    """Écart (borne basse) entre deux boîtes orientées, axes séparateurs ; < 0 : elles se recouvrent."""
    ax1 = [[r1[i][j] for i in range(3)] for j in range(3)]
    ax2 = [[r2[i][j] for i in range(3)] for j in range(3)]
    axes = ax1 + ax2
    for u in ax1:
        for w in ax2:
            c = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            n = sum(t * t for t in c) ** 0.5
            if n > 1e-6:
                axes.append([t / n for t in c])
    d = [c2[i] - c1[i] for i in range(3)]
    best = -1e9
    for L in axes:
        ra = sum(e1[j] * abs(sum(L[i] * ax1[j][i] for i in range(3))) for j in range(3))
        rb = sum(e2[j] * abs(sum(L[i] * ax2[j][i] for i in range(3))) for j in range(3))
        best = max(best, abs(sum(L[i] * d[i] for i in range(3))) - ra - rb)
    return best


# repère des modèles (sol y 0, +Z avant) ; (nom, centre, demi-tailles) relevés dans les scripts Blender
PLATE = ([0.0, 1.14, 2.80], [1.00, 0.12, 1.05])                # convoi_remorque.py : g.box((0, 1.14, 2.80), (1.00, 0.12, 1.05))
CAB_BACK = [("cabine", [0.0, 1.62, 0.45], [0.94, 0.62, 0.75]),  # convoi_tracteur.py : prism_z(... 1.00 à 2.24 ...), -0.30, 1.20
            ("coffre gauche", [0.70, 1.12, -0.72], [0.22, 0.12, 0.22]),
            ("coffre droit", [-0.70, 1.12, -0.72], [0.22, 0.12, 0.22]),
            ("support de la roue de secours", [0.0, 1.03, -0.70], [0.30, 0.06, 0.16]),
            ("roue de secours (boîte englobante)", [0.0, 1.55, -0.70], [0.46, 0.46, 0.18]),
            ("échappement", [0.82, 1.775, -0.42], [0.065, 0.775, 0.065])]
KINGPIN_MODEL, FIFTH_MODEL = [0.0, 1.02, 3.30], [0.0, 1.02, -1.70]


def col_et_cabine():
    print("3. Plaque du col dessinée contre l'arrière de la cabine dessinée (écart en cases, < 0 : l'une dans l'autre) :")
    eye = _r("x", 0)
    first = None
    for yaw in range(0, 91):
        for sgn in (1, -1):
            rb = _r("y", sgn * yaw)
            k = _mv(rb, KINGPIN_MODEL)
            c2 = [v + FIFTH_MODEL[i] - k[i] for i, v in enumerate(_mv(rb, PLATE[0]))]
            gaps = sorted((_gap(c, eye, e, c2, rb, PLATE[1]), n) for n, c, e in CAB_BACK)
            if yaw % 15 == 0 and sgn == 1:
                print("   lacet %2d° : %s %+.2f" % (yaw, gaps[0][1], gaps[0][0]))
            if gaps[0][0] < 0 and first is None:
                first = (yaw, gaps[0][1])
    print("   premier recouvrement : %s" % ("aucun" if first is None else "lacet %d°, %s" % first))


if __name__ == "__main__":
    angles_attelage()
    centre_de_masse()
    col_et_cabine()
