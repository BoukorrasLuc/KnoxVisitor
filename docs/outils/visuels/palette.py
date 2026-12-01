"""Liste les couleurs d'une icone PNG (pixels opaques), triees par frequence.  python3 -I palette.py <img.png> ..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from png_rw import read
from collections import Counter
for p in sys.argv[1:]:
    w, h, px = read(p)
    c = Counter(tuple(px[i:i+3]) for i in range(0, len(px), 4) if px[i+3] > 0)
    print(os.path.basename(p), ' '.join('#%02x%02x%02x:%d' % (k + (v,)) for k, v in c.most_common(14)))
