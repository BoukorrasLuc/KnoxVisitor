"""Rendu isométrique 1x (64 px par case, comme le jeu au zoom 100 %) avec les vrais sprites, sans lumière.
Scène : cells[(x, y)] = {"floor": [base, fondu, ...], "objs": [sprite, ...], "z1f": [sol de l'étage 1, fondus...],
"z1": [objets de l'étage 1, ...], "z2f", "z2", "z3f", "z3"} ; chaque niveau est dessiné après celui du dessous, ses sols
d'abord (comme le jeu)."""
import os, sys, struct, zlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "visuels"))
import spr, font5x7

class Canvas:
    def __init__(self, w, h, bg=(40, 40, 40)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))
    def blend(self, name, X, Y, ymin=0, alpha=1.0, tint=None):
        s = spr.sprite(name)
        if not s: return False
        W, H, pts = s
        px, w, h = self.px, self.w, self.h
        for (i, j, r, g, b, a) in pts:
            if j < ymin: continue
            x = X + i; y = Y + j
            if x < 0 or y < 0 or x >= w or y >= h: continue
            if tint:
                r = r * tint[0] // 255; g = g * tint[1] // 255; b = b * tint[2] // 255
            k = (y * w + x) * 3
            t = a * alpha / 255.0
            if t >= 0.999:
                px[k] = r; px[k + 1] = g; px[k + 2] = b
            else:
                u = 1 - t
                px[k] = int(r * t + px[k] * u); px[k + 1] = int(g * t + px[k + 1] * u); px[k + 2] = int(b * t + px[k + 2] * u)
        return True
    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                k = (y * self.w + x) * 3; self.px[k:k + 3] = bytes(c)
    def text(self, s, x, y, c=(205, 203, 190), k=2, shadow=True):
        pts, tw, th = font5x7.text_pixels(s, k)
        if shadow:
            for dx, dy in pts:
                for ox, oy in ((1, 1), (2, 2)):
                    X, Y = x + dx + ox, y + dy + oy
                    if 0 <= X < self.w and 0 <= Y < self.h:
                        kk = (Y * self.w + X) * 3; self.px[kk:kk + 3] = b"\x14\x14\x14"
        for dx, dy in pts:
            X, Y = x + dx, y + dy
            if 0 <= X < self.w and 0 <= Y < self.h:
                kk = (Y * self.w + X) * 3; self.px[kk:kk + 3] = bytes(c)
        return tw
    def crop(self, x0, y0, x1, y1):
        c = Canvas(x1 - x0, y1 - y0)
        for y in range(y0, y1):
            c.px[(y - y0) * c.w * 3:(y - y0 + 1) * c.w * 3] = self.px[(y * self.w + x0) * 3:(y * self.w + x1) * 3]
        return c
    def save(self, path, alpha_mask=None):
        rows = []
        for y in range(self.h):
            rows.append(b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3]))
        raw = b"".join(rows)
        def chunk(t, b): return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
        open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
                               + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    def save_rgba(self, path, mask):
        """mask : bytearray w*h (0 = transparent)."""
        rows = []
        for y in range(self.h):
            r = bytearray()
            for x in range(self.w):
                k = (y * self.w + x) * 3
                r += self.px[k:k + 3] + bytes((mask[y * self.w + x],))
            rows.append(b"\x00" + bytes(r))
        raw = b"".join(rows)
        def chunk(t, b): return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
        open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
                               + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def screen(x, y, ox, oy, z=0):
    """Coin haut-gauche de la toile 64 x 128 de la case (x, y) ; (ox, oy) = origine."""
    return (x - y) * 32 + ox, (x + y) * 16 + oy - 96 - z * 96

def render(cells, x0, y0, x1, y1, ox=None, oy=None, bg=(40, 40, 40), objs=True, view=None):
    """Rend toutes les cases ; view = (sx0, sy0, sx1, sy1) en pixels écran (origine : case (0,0) en (0,0))."""
    keys = sorted(cells, key=lambda p: (p[0] + p[1], p[0]))
    if view is None:
        xs = [(p[0] - p[1]) * 32 for p in keys]; ys = [(p[0] + p[1]) * 16 for p in keys]
        view = (min(xs), min(ys) - 160, max(xs) + 64, max(ys) + 40)
    sx0, sy0, sx1, sy1 = view
    cv = Canvas(sx1 - sx0, sy1 - sy0, bg)
    ox, oy = -sx0, -sy0
    for p in keys:
        X, Y = screen(p[0], p[1], ox, oy)
        if X < -64 or X > cv.w or Y < -128 or Y > cv.h: continue
        for n in cells[p].get("floor", []):
            if isinstance(n, tuple): cv.blend(n[0], X, Y, 64, alpha=n[1])
            else: cv.blend(n, X, Y, 64)
    if objs:
        for z in (0, 1, 2, 3):
            for key in (("objs",) if z == 0 else ("z%df" % z, "z%d" % z)):
                for p in keys:
                    X, Y = screen(p[0], p[1], ox, oy, z)
                    if X < -64 or X > cv.w or Y < -128 - z * 96 or Y > cv.h: continue
                    for n in cells[p].get(key, []):
                        if isinstance(n, tuple): cv.blend(n[0], X, Y, 0, alpha=n[1])
                        else: cv.blend(n, X, Y, 0)
    return cv

def sheet(names, cols, out, bg=(105, 120, 70), floor_only=True, label=True, cell_h=None):
    W = 64 + 12
    H = cell_h or ((32 if floor_only else 128) + 22)
    rows = (len(names) + cols - 1) // cols
    cv = Canvas(cols * W + 8, rows * H + 8, bg)
    for k, n in enumerate(names):
        cx, cy = 8 + (k % cols) * W, 8 + (k // cols) * H
        if isinstance(n, (list, tuple)):
            for m in n: cv.blend(m, cx, cy - (96 if floor_only else 0))
            lab = n[-1]
        else:
            cv.blend(n, cx, cy - (96 if floor_only else 0)); lab = n
        if label:
            cv.text(lab.rsplit("_", 1)[-1] if not isinstance(n, (list, tuple)) else lab.rsplit("_", 1)[-1], cx, cy + H - 20, k=1)
    cv.save(out)
    return cv
