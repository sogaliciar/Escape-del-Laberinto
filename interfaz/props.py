"""Obstáculos, salidas, edificios y decorados (pixel art ORIGINAL por código).

Los obstáculos se dibujan en un lienzo de 24x28 px nativos. La celda del tablero
ocupa la parte inferior central (x 4..19, y 12..27); lo que sobresale hacia
arriba son copas de árbol, picos de cristal, etc.
"""
import math
import random

import pygame

from interfaz.gfx import (surf, outline, shade, mix, ramp, lit_blob, speckle, poly, pad)

OW, OH = 24, 28            # lienzo de un obstáculo
CELL_X, CELL_Y = 4, 12     # esquina de la celda dentro del lienzo


def R(s, color, x, y, w=1, h=1):
    s.fill(color, (x, y, w, h))


GREEN = ramp((70, 150, 64), 5, dark=0.42, light=1.45)
WOOD = ramp((150, 100, 60), 5, dark=0.5, light=1.35)
STONE = ramp((128, 124, 136), 5, dark=0.38, light=1.4)
BROWN_ROCK = ramp((150, 84, 58), 5, dark=0.42, light=1.38)
SAND = ramp((236, 200, 120), 5, dark=0.6, light=1.12)


# ======================================================================
# GRANJA
# ======================================================================
def ob_oak(seed=1):
    s = surf(OW, OH)
    rng = random.Random(seed)
    trunk = ramp((124, 80, 48), 4, dark=0.5, light=1.3)
    R(s, trunk[1], 10, 17, 4, 10)
    R(s, trunk[0], 12, 17, 2, 10)
    R(s, trunk[2], 10, 17, 1, 9)
    R(s, trunk[1], 8, 25, 2, 2)
    R(s, trunk[0], 14, 25, 2, 2)
    R(s, trunk[0], 9, 26, 7, 1)
    g = ramp((70, 152, 66), 5, dark=0.4, light=1.5)
    lit_blob(s, 12, 14, 9, 6, g, wob=0.1, seed=1, bias=-0.15)
    lit_blob(s, 6.5, 14, 5.5, 5, g, wob=0.14, seed=2)
    lit_blob(s, 17.5, 14, 5.5, 5, g, wob=0.14, seed=3)
    lit_blob(s, 12, 8.5, 7.5, 6.5, g, wob=0.12, seed=4)
    lit_blob(s, 8.5, 5.5, 4.5, 4, g, wob=0.12, seed=5, bias=0.1)
    lit_blob(s, 16, 6.5, 4, 3.6, g, wob=0.12, seed=6)
    speckle(s, rng, g[4], g[0], 46, bounds=(2, 2, 22, 22))
    for x, y in ((6, 13), (17, 11), (13, 17), (9, 8)):          # manzanas
        R(s, (210, 52, 56), x, y, 2, 2)
        s.set_at((x, y), (255, 130, 120))
    return outline(s)


def ob_scarecrow():
    s = surf(OW, OH)
    wood = ramp((150, 104, 62), 4, dark=0.55, light=1.25)
    R(s, wood[1], 11, 13, 2, 14)
    R(s, wood[0], 12, 13, 1, 14)
    R(s, wood[1], 3, 15, 18, 2)
    R(s, wood[0], 3, 16, 18, 1)
    R(s, wood[2], 3, 15, 18, 1)
    # paja en las puntas
    for x, y in ((2, 14), (1, 16), (2, 17), (21, 14), (22, 16), (21, 17), (3, 18), (20, 18)):
        R(s, (240, 204, 90), x, y, 1, 2)
    # camisa a cuadros y peto remendado
    R(s, (214, 84, 72), 7, 16, 10, 8)
    R(s, (160, 52, 52), 14, 16, 3, 8)
    for y in (18, 21):
        R(s, (240, 220, 200), 7, y, 10, 1)
    for x in (9, 13):
        R(s, (240, 220, 200), x, 16, 1, 8)
    R(s, (84, 108, 170), 8, 21, 8, 4)
    R(s, (60, 80, 132), 13, 21, 3, 4)
    R(s, (255, 214, 90), 10, 22, 2, 2)
    # paja del cuello y cabeza de saco
    for x in range(8, 16):
        R(s, (244, 210, 100), x, 14, 1, 2)
    lit_blob(s, 12, 9, 4.8, 4.6, [(150, 112, 70), (190, 148, 92), (222, 184, 124), (240, 212, 156)])
    R(s, (50, 34, 30), 10, 8, 1, 2)
    R(s, (50, 34, 30), 14, 8, 1, 2)
    for x in range(10, 15):
        R(s, (50, 34, 30), x, 11, 1, 1 if x % 2 else 0)
    R(s, (50, 34, 30), 10, 11, 5, 1)
    # sombrero de paja
    R(s, (200, 150, 70), 6, 5, 12, 2)
    R(s, (240, 200, 110), 8, 2, 8, 3)
    R(s, (255, 230, 150), 8, 2, 3, 2)
    R(s, (190, 60, 60), 8, 4, 8, 1)
    # cuervo posado
    R(s, (40, 36, 52), 17, 12, 4, 3)
    R(s, (70, 66, 92), 17, 12, 2, 1)
    R(s, (255, 190, 60), 21, 13, 2, 1)
    R(s, (255, 255, 255), 20, 12, 1, 1)
    return outline(s)


def ob_fence():
    s = surf(OW, OH)
    w = ramp((176, 126, 76), 5, dark=0.5, light=1.3)
    for y in (16, 21):
        R(s, w[2], 2, y, 20, 3)
        R(s, w[3], 2, y, 20, 1)
        R(s, w[0], 2, y + 2, 20, 1)
        for x in (5, 12, 18):                           # vetas
            R(s, w[1], x, y + 1, 3, 1)
    for x in (4, 17):
        R(s, w[2], x, 12, 3, 15)
        R(s, w[3], x, 12, 1, 15)
        R(s, w[0], x + 2, 12, 1, 15)
        R(s, w[3], x, 11, 3, 1)
        R(s, w[4], x + 1, 11, 1, 1)
        R(s, w[1], x, 26, 3, 1)
    # remaches
    for x in (5, 18):
        for y in (17, 22):
            R(s, (80, 56, 44), x, y, 1, 1)
    return outline(s)


def ob_hay():
    s = surf(OW, OH)
    hy = ramp((236, 196, 84), 5, dark=0.6, light=1.12)
    lit_blob(s, 12, 21, 8.5, 5.5, hy, wob=0.05, seed=2)
    R(s, hy[1], 4, 20, 16, 5)
    R(s, hy[2], 4, 20, 16, 2)
    R(s, hy[0], 4, 25, 16, 1)
    rng = random.Random(4)
    for _ in range(26):
        x, y = rng.randrange(5, 19), rng.randrange(17, 26)
        R(s, rng.choice((hy[4], hy[0], hy[3])), x, y, rng.choice((1, 2, 3)), 1)
    for x in (8, 15):                                   # cuerdas
        R(s, (120, 80, 52), x, 17, 1, 9)
    for x, y in ((3, 22), (20, 21), (5, 26), (17, 26)):
        R(s, hy[4], x, y, 2, 1)
    return outline(s)


def ob_pumpkin():
    s = surf(OW, OH)
    pk = ramp((238, 124, 36), 5, dark=0.5, light=1.3)
    vine = ramp((70, 150, 64), 4, dark=0.5, light=1.3)
    R(s, vine[0], 5, 20, 14, 1)
    for cx, cy, rx, ry in ((8, 21, 5, 4), (16, 22, 4, 3.4), (12, 18, 4.6, 3.8)):
        lit_blob(s, cx, cy, rx, ry, pk, wob=0.04)
        for k in (-1, 1):
            pygame.draw.line(s, pk[0], (int(cx + k * rx * 0.45), int(cy - ry * 0.6)),
                             (int(cx + k * rx * 0.5), int(cy + ry * 0.7)))
        R(s, (96, 140, 60), int(cx) - 1, int(cy - ry) - 1, 2, 2)
        R(s, (60, 104, 50), int(cx), int(cy - ry) - 2, 1, 1)
    for x, y in ((4, 18), (20, 19), (14, 26)):
        lit_blob(s, x, y, 2.4, 1.6, vine)
    return outline(s)


# ======================================================================
# MINA
# ======================================================================
def _rock(s, cx, cy, rx, ry, colors, seed, rng, cracks=True):
    lit_blob(s, cx, cy, rx, ry, colors, wob=0.16, seed=seed)
    if cracks:
        x, y = int(cx + 1), int(cy - ry * 0.3)
        for _ in range(4):
            if s.get_at((x, y))[3] > 200:
                s.set_at((x, y), colors[0])
            x += rng.choice((-1, 0, 1))
            y += 1


def ob_copper():
    s = surf(OW, OH)
    rng = random.Random(3)
    g = ramp((90, 86, 98), 5, dark=0.3, light=1.5)
    _rock(s, 12, 20, 9, 7, g, 1, rng)
    for x, y in ((8, 17), (15, 19), (11, 23), (17, 23), (6, 22)):
        R(s, (232, 124, 44), x, y, 2, 2)
        R(s, (255, 190, 90), x, y, 1, 1)
        R(s, (150, 70, 36), x + 1, y + 1, 1, 1)
    return outline(s)


def ob_boulder():
    s = surf(OW, OH)
    rng = random.Random(5)
    g = ramp((170, 92, 62), 5, dark=0.4, light=1.4)
    _rock(s, 12, 20, 9.5, 7.5, g, 2, rng)
    _rock(s, 7, 23, 4, 3, g, 3, rng, cracks=False)
    for x, y in ((14, 17), (9, 21)):
        R(s, g[4], x, y, 2, 1)
    return outline(s)


def ob_stone():
    s = surf(OW, OH)
    rng = random.Random(8)
    g = ramp((136, 132, 140), 5, dark=0.36, light=1.4)
    _rock(s, 11, 21, 7.5, 5.5, g, 4, rng)
    _rock(s, 17, 23, 4, 3, g, 5, rng, cracks=False)
    for x, y in ((6, 20), (8, 19), (17, 22)):               # musgo
        R(s, (86, 148, 76), x, y, 2, 1)
    return outline(s)


def ob_crystal():
    s = surf(OW, OH)
    rng = random.Random(9)
    g = ramp((92, 84, 100), 4, dark=0.4, light=1.3)
    lit_blob(s, 12, 24, 8, 3.2, g, wob=0.1, seed=3)

    def prism(cx, base, h, w, hue):
        d, m, l, hi = hue
        top = base - h
        poly(s, m, [(cx, top), (cx + w, top + 4), (cx + w, base), (cx - w, base), (cx - w, top + 4)])
        poly(s, l, [(cx, top), (cx - w, top + 4), (cx - w, base), (cx - 1, base), (cx - 1, top + 3)])
        poly(s, d, [(cx + 1, top + 3), (cx + w, top + 4), (cx + w, base), (cx + 1, base)])
        R(s, hi, cx - w + 1, top + 5, 1, max(2, h // 2))
        s.set_at((cx - 1, top + 2), (255, 255, 255))

    purple = ((110, 58, 170), (168, 96, 226), (210, 150, 255), (244, 220, 255))
    pink = ((150, 60, 150), (222, 110, 200), (255, 170, 232), (255, 232, 250))
    prism(12, 25, 18, 3, purple)
    prism(7, 26, 11, 2, pink)
    prism(17, 26, 13, 3, purple)
    prism(4, 26, 6, 1, pink)
    for x, y in ((9, 8), (16, 11)):
        s.set_at((x, y), (255, 255, 255))
    return outline(s)


def ob_chest():
    s = surf(OW, OH)
    w = ramp((160, 104, 56), 5, dark=0.45, light=1.3)
    iron = ramp((120, 122, 140), 4, dark=0.4, light=1.4)
    R(s, w[2], 5, 18, 14, 8)                      # cuerpo
    R(s, w[3], 5, 18, 14, 1)
    R(s, w[0], 5, 25, 14, 1)
    R(s, w[1], 16, 18, 3, 8)
    for y in (20, 22, 24):
        R(s, w[1], 6, y, 12, 1)
    # tapa curva
    for i, (x0, wd) in enumerate(((6, 12), (5, 14), (5, 14), (5, 14))):
        R(s, w[3] if i == 0 else w[2], x0, 13 + i, wd, 1)
    R(s, w[4], 7, 13, 6, 1)
    R(s, w[1], 5, 16, 14, 2)
    R(s, w[0], 5, 17, 14, 1)
    # herrajes
    for x in (6, 16):
        R(s, iron[2], x, 14, 2, 12)
        R(s, iron[0], x + 1, 14, 1, 12)
    R(s, iron[3], 6, 14, 1, 1)
    R(s, iron[2], 5, 17, 14, 1)
    # cerradura dorada
    R(s, (255, 214, 80), 11, 17, 3, 4)
    R(s, (255, 244, 170), 11, 17, 3, 1)
    R(s, (150, 100, 30), 12, 19, 1, 1)
    return outline(s)


# ======================================================================
# PLAYA
# ======================================================================
def ob_palm():
    s = surf(OW, OH)
    trunk = ramp((166, 116, 70), 4, dark=0.5, light=1.3)
    pts = [(12, 27), (12, 23), (13, 19), (13, 15), (14, 12)]
    for i in range(len(pts) - 1):
        pygame.draw.line(s, trunk[1], pts[i], pts[i + 1], 3)
        pygame.draw.line(s, trunk[2], (pts[i][0] - 1, pts[i][1]), (pts[i + 1][0] - 1, pts[i + 1][1]))
    for y in range(13, 27, 3):                    # anillos del tronco
        R(s, trunk[0], 11 + (27 - y) // 9, y, 3, 1)
    R(s, trunk[0], 10, 26, 6, 1)
    leaf = ramp((70, 176, 96), 5, dark=0.4, light=1.4)
    cx, cy = 14, 11
    for tx, ty, wd in ((2, 12, 2), (4, 4, 2), (12, 1, 2), (21, 5, 2), (23, 13, 2), (8, 9, 1), (19, 10, 1)):
        pygame.draw.line(s, leaf[2], (cx, cy), (tx, ty), wd)
        pygame.draw.line(s, leaf[4], (cx, cy - 1), (tx, ty - 1), 1)
        pygame.draw.line(s, leaf[0], (cx, cy + 1), (tx, ty + 2), 1)
        mx, my = (cx + tx) // 2, (cy + ty) // 2
        R(s, leaf[1], mx, my + 2, 1, 2)
    lit_blob(s, cx, cy, 2.6, 2.4, ramp((140, 92, 56), 4))
    R(s, (96, 62, 40), 12, 12, 2, 2)
    R(s, (96, 62, 40), 15, 13, 2, 2)
    return outline(s)


def ob_shell():
    s = surf(OW, OH)
    sh = ramp((252, 190, 196), 5, dark=0.6, light=1.08)
    # vieira
    for i in range(7):
        a = math.pi + (i / 6) * math.pi
        for r in range(0, 9):
            x, y = 12 + math.cos(a) * r, 23 + math.sin(a) * r * 0.85
            if 0 <= int(x) < OW and 0 <= int(y) < OH:
                s.set_at((int(x), int(y)), sh[1] if i % 2 else sh[3])
    for yy in range(16, 24):
        for xx in range(3, 22):
            dx, dy = (xx - 12) / 9.0, (yy - 23) / 7.2
            if dx * dx + dy * dy <= 1 and yy <= 23:
                t = (math.atan2(dy, dx) + math.pi) / math.pi
                k = int(t * 7) % 2
                lum = 2 + (1 if dy < -0.55 else 0) - (1 if dx > 0.4 else 0)
                s.set_at((xx, yy), sh[max(0, min(4, lum + (1 if k else 0) - 1))])
    R(s, sh[0], 8, 23, 8, 2)
    R(s, (244, 230, 222), 9, 24, 6, 2)
    R(s, (200, 150, 150), 10, 25, 4, 1)
    R(s, sh[4], 8, 18, 2, 1)
    R(s, (255, 255, 255), 14, 20, 1, 1)
    return outline(s)


def ob_starfish():
    s = surf(OW, OH)
    cx, cy = 12, 21
    pts = []
    for i in range(10):
        r = 9 if i % 2 == 0 else 3.6
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.95))
    poly(s, (232, 108, 52), pts)
    # mitad iluminada
    poly(s, (255, 156, 70), [(cx, cy)] + pts[7:] + pts[:2])
    poly(s, (255, 196, 110), [(cx, cy), pts[0], pts[1], (cx + 1, cy - 1)])
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        for r in (3, 5.5, 7.5):
            x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.95
            R(s, (255, 236, 160), int(x), int(y), 1, 1)
    R(s, (180, 70, 40), cx - 1, cy, 2, 1)
    return outline(s)


def ob_searock():
    s = surf(OW, OH)
    rng = random.Random(12)
    g = ramp((78, 98, 128), 5, dark=0.36, light=1.5)
    _rock(s, 12, 20, 9, 7, g, 6, rng)
    _rock(s, 6, 23, 3.6, 3, g, 7, rng, cracks=False)
    # percebes y alga
    for x, y in ((9, 18), (11, 17), (16, 20), (14, 23)):
        R(s, (236, 232, 220), x, y, 2, 1)
    for x, h in ((17, 5), (19, 3)):
        for k in range(h):
            R(s, (62, 156, 96) if k % 2 else (90, 190, 120), x + (k % 2), 25 - k, 1, 1)
    R(s, g[4], 8, 15, 3, 1)
    return outline(s)


def ob_crab():
    s = surf(OW, OH)
    c = ramp((214, 64, 52), 5, dark=0.45, light=1.35)
    lit_blob(s, 12, 21, 7.5, 4.8, c, wob=0.05)
    for k in (-1, 1):                              # patas
        for i in range(3):
            x = 12 + k * (6 + i)
            R(s, c[0], x, 22 + i // 2, 1, 3)
            R(s, c[1], x - k, 24, 1, 1)
        # pinzas levantadas
        x0 = 12 + k * 8
        R(s, c[2], x0 - 1 if k < 0 else x0, 15, 3, 4)
        R(s, c[3], x0 - 1 if k < 0 else x0, 15, 1, 3)
        R(s, (30, 26, 32), x0 + (0 if k > 0 else 1), 16, 1, 2)
        R(s, c[1], 12 + k * 6, 18, 2, 3)
    # ojos
    for x in (9, 14):
        R(s, c[1], x + 0, 15, 1, 3)
        R(s, (255, 255, 255), x - 1, 13, 3, 3)
        R(s, (24, 20, 30), x, 14, 1, 2)
    return outline(s)


# ======================================================================
# Salidas
# ======================================================================
def exit_mine():
    """Boca de la mina por la que se ve la luz del día (16x16)."""
    s = surf(16, 16)
    rock = ramp((120, 84, 60), 4, dark=0.45, light=1.3)
    s.fill(rock[1])
    R(s, rock[2], 0, 0, 16, 2)
    R(s, rock[0], 0, 14, 16, 2)
    R(s, (255, 248, 214), 4, 3, 8, 13)
    R(s, (255, 248, 214), 5, 2, 6, 1)
    R(s, (160, 220, 250), 5, 3, 6, 5)
    R(s, (255, 252, 230), 7, 4, 2, 2)
    R(s, (120, 186, 84), 4, 11, 8, 5)
    R(s, (86, 150, 70), 5, 12, 6, 1)
    wd = ramp((150, 100, 56), 4, dark=0.5, light=1.3)
    R(s, wd[1], 2, 2, 2, 14)
    R(s, wd[1], 12, 2, 2, 14)
    R(s, wd[3], 2, 2, 1, 14)
    R(s, wd[0], 13, 2, 1, 14)
    R(s, wd[2], 1, 1, 14, 2)
    R(s, wd[0], 1, 3, 14, 1)
    R(s, (255, 206, 90), 7, 3, 2, 2)           # farolito
    return s


def bridge_sprite(w=34, h=16):
    """Puente de madera horizontal (se dibuja sobre el agua)."""
    s = surf(w, h)
    pl = ramp((184, 132, 80), 5, dark=0.5, light=1.3)
    R(s, pl[0], 0, 3, w, h - 5)
    for x in range(0, w, 4):
        R(s, pl[2] if (x // 4) % 2 else pl[3], x, 4, 3, h - 8)
        R(s, pl[4], x, 4, 3, 1)
        R(s, pl[0], x + 3, 4, 1, h - 8)
    R(s, pl[1], 0, 2, w, 2)
    R(s, pl[4], 0, 2, w, 1)
    R(s, pl[1], 0, h - 4, w, 2)
    R(s, pl[0], 0, h - 3, w, 1)
    for x in (1, w // 2 - 1, w - 4):
        R(s, pl[2], x, 0, 3, 5)
        R(s, pl[3], x, 0, 1, 5)
        R(s, pl[2], x, h - 6, 3, 6)
        R(s, pl[0], x + 2, h - 6, 1, 6)
    return outline(s)


def boat_sprite(w=24, h=24):
    """Barquito de vela (para la salida de la playa)."""
    s = surf(w, h)
    hull = ramp((170, 104, 56), 5, dark=0.45, light=1.35)
    poly(s, hull[2], [(2, 14), (21, 14), (18, 20), (5, 20)])
    poly(s, hull[3], [(2, 14), (21, 14), (20, 16), (3, 16)])
    poly(s, hull[0], [(5, 19), (18, 19), (18, 20), (5, 20)])
    R(s, hull[4], 3, 14, 6, 1)
    R(s, (236, 210, 140), 2, 13, 20, 1)
    R(s, (110, 70, 44), 11, 2, 2, 12)
    R(s, (150, 100, 60), 11, 2, 1, 12)
    poly(s, (252, 248, 238), [(13, 2), (13, 12), (20, 12)])
    poly(s, (224, 218, 208), [(13, 8), (13, 12), (20, 12), (17, 9)])
    R(s, (222, 70, 78), 14, 7, 5, 1)
    R(s, (222, 70, 78), 15, 9, 4, 1)
    R(s, (222, 70, 78), 7, 2, 4, 3)                # banderín
    R(s, (255, 130, 130), 7, 2, 2, 1)
    poly(s, (246, 240, 226), [(10, 5), (10, 12), (4, 12)])
    R(s, (60, 44, 40), 7, 15, 2, 2)
    R(s, (255, 214, 120), 7, 15, 1, 1)
    return outline(s)


def pier_sprite(w=20, h=12):
    s = surf(w, h)
    pl = ramp((170, 122, 74), 5, dark=0.5, light=1.3)
    R(s, pl[0], 0, 2, w, h - 4)
    for x in range(0, w, 4):
        R(s, pl[2] if (x // 4) % 2 else pl[3], x, 2, 3, h - 5)
        R(s, pl[4], x, 2, 3, 1)
    for x in (2, w - 4):
        R(s, pl[1], x, 0, 2, 3)
        R(s, pl[1], x, h - 3, 2, 3)
    return outline(s)


# ======================================================================
# Edificios y decorados
# ======================================================================
def cabin_sprite():
    """Cabaña de madera con techo verde, porche y chimenea (40x34)."""
    s = surf(40, 34)
    wood = ramp((176, 120, 72), 5, dark=0.5, light=1.3)
    roof = ramp((78, 128, 82), 5, dark=0.45, light=1.4)
    # chimenea
    st = ramp((132, 128, 138), 4, dark=0.45, light=1.3)
    R(s, st[1], 28, 2, 6, 10)
    R(s, st[3], 28, 2, 2, 10)
    R(s, st[0], 32, 2, 2, 10)
    R(s, st[2], 27, 2, 8, 2)
    # paredes
    R(s, wood[2], 5, 16, 30, 16)
    for y in range(17, 32, 3):
        R(s, wood[1], 5, y, 30, 1)
        R(s, wood[3], 5, y + 1, 30, 1)
    R(s, wood[0], 5, 31, 30, 1)
    R(s, wood[0], 32, 16, 3, 16)
    # techo
    poly(s, roof[2], [(1, 18), (20, 2), (39, 18)])
    poly(s, roof[3], [(1, 18), (20, 2), (20, 6), (7, 18)])
    for i in range(4):
        y = 6 + i * 3
        R(s, roof[1], 20 - (y - 2), y, 2 * (y - 2) + 1, 1)
    R(s, roof[0], 1, 18, 38, 1)
    R(s, roof[4], 20, 2, 1, 3)
    # puerta
    R(s, (96, 60, 40), 16, 21, 8, 11)
    R(s, (130, 86, 54), 16, 21, 3, 11)
    R(s, (255, 214, 90), 22, 27, 1, 1)
    R(s, (80, 50, 36), 15, 20, 10, 1)
    # ventanas encendidas
    for wx in (8, 27):
        R(s, (90, 56, 40), wx - 1, 20, 7, 7)
        R(s, (255, 226, 150), wx, 21, 5, 5)
        R(s, (255, 250, 200), wx, 21, 2, 2)
        R(s, (90, 56, 40), wx + 2, 21, 1, 5)
        R(s, (90, 56, 40), wx, 23, 5, 1)
    # tablones del porche y macetas
    R(s, wood[3], 12, 32, 16, 2)
    R(s, wood[0], 12, 33, 16, 1)
    R(s, (222, 90, 110), 7, 27, 2, 2)
    R(s, (86, 150, 70), 7, 29, 2, 2)
    return outline(s)


def mine_entrance_sprite():
    s = surf(40, 34)
    rock = ramp((120, 84, 60), 5, dark=0.4, light=1.4)
    rng = random.Random(4)
    lit_blob(s, 20, 26, 19, 10, rock, wob=0.08, seed=1)
    lit_blob(s, 8, 14, 8, 8, rock, wob=0.14, seed=2)
    lit_blob(s, 31, 14, 8, 8, rock, wob=0.14, seed=3)
    lit_blob(s, 20, 8, 12, 6, rock, wob=0.1, seed=4)
    speckle(s, rng, rock[4], rock[0], 40)
    R(s, (22, 14, 18), 11, 13, 18, 20)
    R(s, (12, 8, 12), 13, 15, 14, 18)
    wd = ramp((150, 102, 58), 4, dark=0.5, light=1.3)
    R(s, wd[1], 9, 11, 3, 22)
    R(s, wd[1], 28, 11, 3, 22)
    R(s, wd[3], 9, 11, 1, 22)
    R(s, wd[0], 30, 11, 1, 22)
    R(s, wd[2], 8, 9, 24, 3)
    R(s, wd[3], 8, 9, 24, 1)
    R(s, wd[0], 8, 11, 24, 1)
    R(s, (255, 206, 90), 19, 12, 2, 3)
    R(s, (255, 244, 170), 19, 12, 1, 1)
    for x in range(14, 27, 4):
        R(s, (84, 60, 44), x, 30, 2, 3)
    return outline(s)


def cave_sprite():
    s = surf(40, 34)
    rock = ramp((108, 114, 132), 5, dark=0.4, light=1.4)
    rng = random.Random(6)
    lit_blob(s, 20, 26, 19, 10, rock, wob=0.08, seed=5)
    lit_blob(s, 9, 15, 8, 8, rock, wob=0.14, seed=6)
    lit_blob(s, 31, 15, 8, 8, rock, wob=0.14, seed=7)
    lit_blob(s, 20, 9, 11, 7, rock, wob=0.1, seed=8)
    speckle(s, rng, rock[4], rock[0], 40)
    R(s, (24, 20, 34), 12, 16, 16, 18)
    R(s, (34, 28, 44), 13, 14, 14, 3)
    R(s, (255, 196, 96), 17, 22, 6, 12)
    R(s, (255, 230, 150), 18, 23, 2, 8)
    for x, y in ((5, 20), (34, 22), (9, 10)):
        R(s, (72, 156, 100), x, y, 2, 1)
    return outline(s)


def pine_sprite(h=30):
    s = surf(20, h)
    R(s, (110, 70, 44), 9, h - 7, 3, 7)
    g = ramp((46, 126, 76), 5, dark=0.4, light=1.5)
    tiers = [(18, h - 20), (14, h - 29 if h > 29 else 2), (10, 2)]
    y = 3
    for i, w in enumerate((8, 12, 16)):
        top, bot = y, y + 9
        poly(s, g[2], [(10, top), (10 - w // 2, bot), (10 + w // 2, bot)])
        poly(s, g[3], [(10, top), (10 - w // 2, bot), (10, bot)])
        poly(s, g[0], [(10 + w // 2, bot), (10 + 1, bot), (10 + w // 2 - 2, bot - 3)])
        R(s, g[0], 10 - w // 2 + 1, bot, w - 2, 1)
        y += 7
    return outline(s)


def bush_sprite(flowers=True, seed=1):
    s = surf(20, 14)
    rng = random.Random(seed)
    g = ramp((60, 140, 64), 5, dark=0.38, light=1.5)
    lit_blob(s, 10, 8, 8, 5, g, wob=0.12, seed=seed)
    lit_blob(s, 5, 8, 4.5, 3.6, g, wob=0.14, seed=seed + 1)
    lit_blob(s, 15, 8, 4.5, 3.6, g, wob=0.14, seed=seed + 2)
    speckle(s, rng, g[4], g[0], 14)
    if flowers:
        for x, y in ((6, 6), (12, 5), (15, 8), (9, 9)):
            R(s, rng.choice(((255, 130, 160), (255, 244, 200), (255, 214, 90))), x, y, 1, 1)
    return outline(s)


def well_sprite():
    s = surf(24, 30)
    st = ramp((140, 136, 146), 5, dark=0.42, light=1.3)
    wd = ramp((150, 100, 60), 4, dark=0.5, light=1.3)
    R(s, st[2], 3, 16, 18, 12)
    for y in (18, 21, 24):
        R(s, st[1], 3, y, 18, 1)
    for x in (8, 14):
        R(s, st[1], x, 16, 1, 12)
    R(s, st[3], 3, 16, 18, 2)
    R(s, st[0], 3, 27, 18, 1)
    R(s, st[0], 17, 16, 4, 12)
    R(s, (44, 90, 140), 5, 14, 14, 3)
    R(s, (90, 160, 220), 6, 14, 6, 1)
    R(s, wd[1], 4, 4, 2, 14)
    R(s, wd[1], 18, 4, 2, 14)
    poly(s, (176, 84, 70), [(1, 6), (12, 0), (23, 6)])
    poly(s, (210, 120, 96), [(1, 6), (12, 0), (12, 2), (5, 6)])
    R(s, (120, 56, 52), 1, 6, 22, 1)
    R(s, wd[3], 6, 9, 12, 1)
    R(s, (200, 200, 210), 11, 10, 1, 4)
    return outline(s)


def crops_sprite(w=36):
    """Hilera de coles/zanahorias de huerto."""
    s = surf(w, 14)
    soil = ramp((130, 84, 52), 4, dark=0.5, light=1.2)
    R(s, soil[1], 0, 8, w, 5)
    R(s, soil[2], 0, 8, w, 1)
    R(s, soil[0], 0, 12, w, 1)
    g = ramp((84, 170, 76), 4, dark=0.45, light=1.4)
    for x in range(2, w - 2, 7):
        lit_blob(s, x + 2, 6, 3.4, 3, g, wob=0.15, seed=x)
        R(s, (255, 150, 60), x + 2, 4, 1, 1)
    return outline(s)


def minecart_sprite():
    s = surf(24, 18)
    m = ramp((120, 122, 138), 5, dark=0.4, light=1.35)
    R(s, m[1], 3, 4, 18, 9)
    R(s, m[3], 3, 4, 18, 1)
    R(s, m[0], 3, 12, 18, 1)
    R(s, m[0], 17, 4, 4, 9)
    R(s, (140, 90, 60), 4, 1, 16, 4)
    for x, y in ((6, 0), (10, 1), (15, 0), (12, 0)):
        R(s, (255, 196, 70), x, y + 1, 2, 2)
        R(s, (255, 244, 170), x, y + 1, 1, 1)
    for x in (6, 16):
        lit_blob(s, x, 14, 2.5, 2.5, ramp((60, 56, 70), 3))
    return outline(s)


def crate_sprite():
    s = surf(14, 14)
    w = ramp((170, 118, 70), 5, dark=0.5, light=1.3)
    R(s, w[2], 1, 2, 12, 11)
    R(s, w[3], 1, 2, 12, 1)
    R(s, w[0], 1, 12, 12, 1)
    R(s, w[0], 1, 2, 1, 11)
    R(s, w[0], 12, 2, 1, 11)
    for i in range(10):
        R(s, w[1], 2 + i // 1, 3 + i, 1, 1)
    R(s, w[1], 1, 7, 12, 1)
    return outline(s)


def palm_big():
    s = surf(30, 36)
    trunk = ramp((166, 116, 70), 4, dark=0.5, light=1.3)
    pygame.draw.line(s, trunk[1], (14, 35), (17, 16), 4)
    pygame.draw.line(s, trunk[2], (13, 35), (16, 16), 1)
    for y in range(17, 34, 3):
        R(s, trunk[0], 13 + (35 - y) // 12, y, 4, 1)
    leaf = ramp((70, 176, 96), 5, dark=0.4, light=1.4)
    for tx, ty in ((1, 17), (4, 6), (14, 1), (26, 6), (29, 17), (9, 11), (22, 11)):
        pygame.draw.line(s, leaf[2], (17, 14), (tx, ty), 3)
        pygame.draw.line(s, leaf[4], (17, 13), (tx, ty - 1), 1)
        pygame.draw.line(s, leaf[0], (17, 15), (tx, ty + 2), 1)
    lit_blob(s, 17, 15, 3, 3, ramp((140, 92, 56), 4))
    return outline(s)


def umbrella_sprite():
    s = surf(28, 28)
    R(s, (150, 100, 60), 13, 8, 2, 19)
    cols = ((226, 70, 80), (250, 244, 230))
    for i in range(7):
        x0 = 1 + i * 4
        poly(s, cols[i % 2], [(14, 2), (x0, 11), (x0 + 4, 11)])
    R(s, (160, 44, 56), 1, 11, 26, 1)
    return outline(s)


def cloud_sprite():
    s = surf(34, 14)
    for cx, cy, r in ((9, 9, 4), (16, 7, 6), (24, 9, 5), (17, 10, 6)):
        pygame.draw.circle(s, (255, 253, 246), (cx, cy), r)
    pygame.draw.rect(s, (255, 253, 246), (7, 9, 20, 4))
    pygame.draw.rect(s, (226, 232, 246), (8, 12, 20, 1))
    return s


OBSTACLES = {
    "farm": [ob_oak, ob_scarecrow, ob_fence, ob_hay, ob_pumpkin],
    "mine": [ob_copper, ob_crystal, ob_boulder, ob_chest, ob_stone],
    "beach": [ob_palm, ob_shell, ob_crab, ob_searock, ob_starfish],
}
