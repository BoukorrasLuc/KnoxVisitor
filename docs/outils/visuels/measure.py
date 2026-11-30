"""Mesure le style d'icones PNG : taille, boite utile, couleurs, saturation, contour.
  python3 -I measure.py <img.png> ...
contour = pixels opaques touchant un pixel transparent (voisinage 4) ; on donne leur luminance moyenne
et la part de pixels sombres (lum < 60) parmi eux ; epaisseur = 1 si le pixel interieur voisin du contour est clair."""
import sys, os, colorsys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from png_rw import read
def lum(r, g, b): return 0.299*r + 0.587*g + 0.114*b
rows = []
for p in sys.argv[1:]:
    w, h, px = read(p)
    A = lambda x, y: px[(y*w+x)*4+3] if 0 <= x < w and 0 <= y < h else 0
    C = lambda x, y: tuple(px[(y*w+x)*4:(y*w+x)*4+3])
    op = [(x, y) for y in range(h) for x in range(w) if A(x, y) > 127]
    xs = [x for x, y in op]; ys = [y for x, y in op]
    edge = [(x, y) for x, y in op if min(A(x+1, y), A(x-1, y), A(x, y+1), A(x, y-1)) <= 127]
    inner = [(x, y) for x, y in op if (x, y) not in set(edge)]
    el = [lum(*C(x, y)) for x, y in edge]
    dark = sum(1 for v in el if v < 60) / max(1, len(el))
    # second ring: inner pixels touching an edge pixel
    es = set(edge)
    ring2 = [(x, y) for x, y in inner if any((x+dx, y+dy) in es for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))]
    r2d = sum(1 for x, y in ring2 if lum(*C(x, y)) < 60) / max(1, len(ring2))
    il = [C(x, y) for x, y in inner]
    n = max(1, len(il))
    mr = sum(c[0] for c in il)/n; mg = sum(c[1] for c in il)/n; mb = sum(c[2] for c in il)/n
    sats = [colorsys.rgb_to_hsv(c[0]/255, c[1]/255, c[2]/255)[1] for c in il]
    vals = [colorsys.rgb_to_hsv(c[0]/255, c[1]/255, c[2]/255)[2] for c in il]
    ncol = len(set(C(x, y) for x, y in op))
    semi = sum(1 for y in range(h) for x in range(w) if 0 < A(x, y) < 255)
    ec = [C(x, y) for x, y in edge if lum(*C(x, y)) < 60]
    if ec: e_avg = tuple(round(sum(c[i] for c in ec)/len(ec)) for i in range(3))
    else: e_avg = None
    print(f"{os.path.basename(p)[:-4]:32s} {w}x{h} boite {max(xs)-min(xs)+1}x{max(ys)-min(ys)+1} opaques {len(op):4d} "
          f"couleurs {ncol:3d} semi-alpha {semi:3d} moy RVB ({mr:.0f},{mg:.0f},{mb:.0f}) sat {sum(sats)/n:.2f} val {sum(vals)/n:.2f} "
          f"contour sombre {dark:.0%} (2e anneau sombre {r2d:.0%}) couleur contour {e_avg}")
