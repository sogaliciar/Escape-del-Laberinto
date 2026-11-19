"""Herramientas de dibujo pixel art (todo ORIGINAL, generado por código).

Se dibuja en "píxeles nativos" y luego se amplía con `scaled` sin suavizado.
Lo que más acerca el resultado al estilo de los juegos de granja:
  * contornos suaves: cada borde es una versión oscura del color vecino,
  * volúmenes con 4-5 tonos y tramado (dithering) en vez de colores planos,
  * texturas con ruido en lugar de baldosas repetidas.
"""
import math
import random

import pygame


# ----------------------------------------------------------------------
# Básicos
# ----------------------------------------------------------------------
def surf(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def scaled(s, k=3):
    return pygame.transform.scale(s, (s.get_width() * k, s.get_height() * k))


def shade(c, f):
    """Multiplica el brillo de un color (f < 1 oscurece, f > 1 aclara)."""
    return (max(0, min(255, int(c[0] * f))), max(0, min(255, int(c[1] * f))),
            max(0, min(255, int(c[2] * f))))


def mix(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


def ramp(base, n=5, dark=0.52, light=1.28, warm=0.0):
    """Rampa de n tonos de oscuro a claro (los oscuros se enfrían, los claros se calientan)."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        f = dark + (light - dark) * t
        c = shade(base, f)
        if warm:
            c = (min(255, int(c[0] + warm * 30 * t)), c[1], max(0, int(c[2] - warm * 20 * t) + int(14 * (1 - t) * warm)))
        out.append(c)
    return out


def outline(s, factor=0.36):
    """Contorno suave de 1 px: cada píxel del borde toma el color del vecino, oscurecido."""
    w, h = s.get_size()
    mask = pygame.mask.from_surface(s, 24)
    out = s.copy()
    for x in range(w):
        for y in range(h):
            if mask.get_at((x, y)):
                continue
            best = None
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and mask.get_at((nx, ny)):
                    c = s.get_at((nx, ny))
                    if best is None or sum(c[:3]) < sum(best[:3]):
                        best = c
            if best is not None:
                out.set_at((x, y), (*shade(best, factor), 255))
    return out


def pad(s, m=1):
    """Añade margen transparente (para que el contorno quepa)."""
    out = surf(s.get_width() + 2 * m, s.get_height() + 2 * m)
    out.blit(s, (m, m))
    return out


def from_pattern(rows, palette):
    h, w = len(rows), len(rows[0])
    s = surf(w, h)
    for y, row in enumerate(rows):
        assert len(row) == w, f"fila {y} mide {len(row)} y se esperaba {w}"
        for x, ch in enumerate(row):
            if ch != ".":
                s.set_at((x, y), palette[ch])
    return s


def sprinkle(s, rng, colors, count, area=None):
    w, h = area if area else s.get_size()
    for _ in range(count):
        s.set_at((rng.randrange(w), rng.randrange(h)), rng.choice(colors))


# ----------------------------------------------------------------------
# Ruido de valor (para suelos con variación suave)
# ----------------------------------------------------------------------
class Noise:
    def __init__(self, seed, cell=10, size=512):
        rng = random.Random(seed)
        self.cell = cell
        n = size // cell + 3
        self.grid = [[rng.random() for _ in range(n)] for _ in range(n)]

    def at(self, x, y):
        gx, gy = x / self.cell, y / self.cell
        ix, iy = int(gx), int(gy)
        fx, fy = gx - ix, gy - iy
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        g = self.grid
        a = g[iy][ix] + (g[iy][ix + 1] - g[iy][ix]) * fx
        b = g[iy + 1][ix] + (g[iy + 1][ix + 1] - g[iy + 1][ix]) * fx
        return a + (b - a) * fy


# ----------------------------------------------------------------------
# Volúmenes con luz: esferas deformadas con tramado
# ----------------------------------------------------------------------
_BAYER = ((0.125, 0.625), (0.875, 0.375))
_LIGHT = (-0.55, -0.7, 0.45)
_LN = math.sqrt(sum(v * v for v in _LIGHT))
LIGHT = tuple(v / _LN for v in _LIGHT)


def lit_blob(s, cx, cy, rx, ry, colors, wob=0.0, seed=0, light=LIGHT, bias=0.0):
    """Dibuja una "esfera" irregular iluminada. colors va de oscuro a claro."""
    n = len(colors)
    x0, x1 = int(cx - rx * (1 + wob)) - 1, int(cx + rx * (1 + wob)) + 2
    y0, y1 = int(cy - ry * (1 + wob)) - 1, int(cy + ry * (1 + wob)) + 2
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            r2 = dx * dx + dy * dy
            if wob:
                ang = math.atan2(dy, dx)
                k = 1 + wob * (math.sin(3 * ang + seed) + 0.6 * math.sin(5 * ang + seed * 2.3)) / 1.6
            else:
                k = 1.0
            if r2 > k * k:
                continue
            if x < 0 or y < 0 or x >= s.get_width() or y >= s.get_height():
                continue
            nx, ny = dx / k, dy / k
            nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
            lum = nx * light[0] + ny * light[1] + nz * light[2] + bias
            t = max(0.0, min(1.0, (lum + 0.25) / 1.25)) * (n - 1)
            base = int(t)
            frac = t - base
            if base < n - 1 and frac > _BAYER[y & 1][x & 1]:
                base += 1
            s.set_at((x, y), colors[min(n - 1, base)])


def speckle(s, rng, light, dark, count, bounds=None, region=None):
    """Motitas claras/oscuras SOLO sobre píxeles ya dibujados (textura de hojas, roca...)."""
    w, h = s.get_size()
    x0, y0, x1, y1 = bounds or (0, 0, w, h)
    tries = 0
    done = 0
    while done < count and tries < count * 12:
        tries += 1
        x, y = rng.randrange(x0, x1), rng.randrange(y0, y1)
        if s.get_at((x, y))[3] < 200:
            continue
        mid = (y0 + y1) / 2
        col = light if (y < mid and rng.random() < 0.7) or rng.random() < 0.25 else dark
        s.set_at((x, y), col)
        if rng.random() < 0.5 and x + 1 < w and s.get_at((x + 1, y))[3] > 200:
            s.set_at((x + 1, y), col)
        done += 1


def poly(s, color, pts):
    pygame.draw.polygon(s, color, pts)


def drop_shadow(w, h, alpha=70):
    sh = surf(w, h)
    pygame.draw.ellipse(sh, (0, 0, 0, alpha), (0, 0, w, h))
    return sh


# ----------------------------------------------------------------------
# Empedrado (cobbles) con celdas de Voronoi: piedras con luz y juntas oscuras
# ----------------------------------------------------------------------
def cobble(w, h, rng, cell, base, mortar, jitter=0.38, variation=0.18, rect=None):
    """Textura de piedras irregulares. base = color medio de la piedra."""
    seeds = {}
    gw, gh = w // cell + 3, h // cell + 3
    for gy in range(-1, gh):
        for gx in range(-1, gw):
            seeds[(gx, gy)] = ((gx + 0.5 + rng.uniform(-jitter, jitter)) * cell,
                               (gy + 0.5 + rng.uniform(-jitter, jitter)) * cell,
                               1 + rng.uniform(-variation, variation))
    s = pygame.Surface((w, h))
    for y in range(h):
        gy0 = y // cell
        for x in range(w):
            if rect is not None and not rect(x, y):
                continue
            gx0 = x // cell
            d1 = d2 = 1e9
            best = None
            for gy in (gy0 - 1, gy0, gy0 + 1):
                for gx in (gx0 - 1, gx0, gx0 + 1):
                    sx, sy, f = seeds[(gx, gy)]
                    d = (x - sx) ** 2 + (y - sy) ** 2
                    if d < d1:
                        d2, d1, best = d1, d, (sx, sy, f)
                    elif d < d2:
                        d2 = d
            sx, sy, f = best
            gap = math.sqrt(d2) - math.sqrt(d1)
            if gap < 1.25:
                s.set_at((x, y), mortar)
                continue
            # luz arriba-izquierda: la piedra es más clara cerca de su borde superior/izquierdo
            ox, oy = (x - sx) / cell, (y - sy) / cell
            lum = -(ox + oy) * 0.55
            c = shade(base, f * (1 + lum * 0.55))
            if gap < 2.4:
                c = shade(c, 0.82 if (ox + oy) > 0 else 1.1)
            s.set_at((x, y), c)
    return s
