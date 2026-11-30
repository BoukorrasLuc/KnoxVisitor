"""Toile RVB pour les planches (lignes de tuples), texte 5x7 en majuscules sans accents (font5x7)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font5x7 import text_pixels
from rendu3d import write_png, read_png


class Toile:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.p = [[bg] * w for _ in range(h)]

    def rect(self, x, y, w, h, c, a=1.0):
        for yy in range(max(0, y), min(self.h, y + h)):
            row = self.p[yy]
            for xx in range(max(0, x), min(self.w, x + w)):
                if a >= 1:
                    row[xx] = c
                else:
                    o = row[xx]
                    row[xx] = tuple(int(o[k] * (1 - a) + c[k] * a) for k in range(3))

    def border(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c); self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c); self.rect(x + w - 1, y, 1, h, c)

    def text(self, s, x, y, c, k=1):
        px, w, h = text_pixels(s, k)
        for dx, dy in px:
            if 0 <= x + dx < self.w and 0 <= y + dy < self.h:
                self.p[y + dy][x + dx] = c
        return w

    def text_w(self, s, k=1):
        return text_pixels(s, k)[1]

    def paste(self, img, x0, y0, k=1):
        """Colle une image RGBA (lignes de tuples) agrandie k fois (plus proche voisin), avec alpha."""
        for y, row in enumerate(img):
            for x, c in enumerate(row):
                a = c[3] if len(c) > 3 else 255
                if a == 0:
                    continue
                for j in range(k):
                    yy = y0 + y * k + j
                    if not 0 <= yy < self.h:
                        continue
                    line = self.p[yy]
                    for i in range(k):
                        xx = x0 + x * k + i
                        if 0 <= xx < self.w:
                            if a >= 255:
                                line[xx] = c[:3]
                            else:
                                o = line[xx]; t = a / 255
                                line[xx] = tuple(int(o[q] * (1 - t) + c[q] * t) for q in range(3))

    def paste_scaled(self, img, x0, y0, size):
        """Réduit une icône carrée RGBA à size px par moyenne de surface (comme le filtrage linéaire du jeu)."""
        n = len(img); s = n / size
        for y in range(size):
            for x in range(size):
                acc = [0.0, 0.0, 0.0]; aw = 0.0; tot = 0.0
                fy0, fy1, fx0, fx1 = y * s, (y + 1) * s, x * s, (x + 1) * s
                for sy in range(int(fy0), min(n, int(math.ceil(fy1)))):
                    wy = min(fy1, sy + 1) - max(fy0, sy)
                    for sx in range(int(fx0), min(n, int(math.ceil(fx1)))):
                        wx = min(fx1, sx + 1) - max(fx0, sx); wgt = wx * wy; tot += wgt
                        q = img[sy][sx]
                        if q[3]:
                            aw += wgt * q[3] / 255
                            for k in range(3): acc[k] += q[k] * wgt * q[3] / 255
                if aw > 0:
                    c = tuple(int(round(acc[k] / aw)) for k in range(3))
                    self.rect(x0 + x, y0 + y, 1, 1, c, aw / tot)

    def save(self, path):
        write_png(path, self.p)


def crop(img, x0, y0, w, h):
    return [row[x0:x0 + w] for row in img[y0:y0 + h]]
