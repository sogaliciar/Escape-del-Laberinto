"""Suelos, tablero, marcos, fondos y agua animada (pixel art ORIGINAL por código).

Todo se genera en píxeles nativos (la pantalla mide 320x226 nativos = 960x678).
Orden de dibujo de un nivel (ver scenes.LevelScene.draw):
    fondo -> marco -> agua animada -> tablero (suelo+obstáculos) -> salida -> personajes
"""
import math
import random
from collections import deque

import pygame

from interfaz import props as P
from interfaz.gfx import (surf, scaled, shade, mix, ramp, lit_blob, speckle, poly, outline,
                 Noise, cobble)
from interfaz.settings import GRID, NATIVE_TILE as N, SCALE, BOARD_X, BOARD_Y, FRAME, INNER_X, INNER_Y

NATIVE_W, NATIVE_H = 320, 226
NBX, NBY = BOARD_X // SCALE, BOARD_Y // SCALE          # esquina del marco (8, 16)
NFR = FRAME // SCALE                                    # grosor del marco (8)
NIX, NIY = INNER_X // SCALE, INNER_Y // SCALE           # esquina del tablero (16, 24)
NBOARD = GRID * N                                       # 160
NFRAME = NBOARD + 2 * NFR                               # 176
PANEL_NX = 576 // SCALE                                 # 192: donde empieza el panel

# margen extra del lienzo del tablero (para copas de árbol que sobresalen)
MARGIN_L, MARGIN_T = 4, 12
BOARD_CANVAS = (NBOARD + 2 * MARGIN_L, NBOARD + MARGIN_T + 4)


def R(s, color, x, y, w=1, h=1):
    s.fill(color, (x, y, w, h))


def exit_cell_rect():
    """Celda de salida (10,10) en coordenadas nativas de pantalla."""
    return pygame.Rect(NIX + (GRID - 1) * N, NIY, N, N)


# ======================================================================
# Suelos
# ======================================================================
def _noise_ramp_fill(s, rect, colors, noise_a, noise_b, lo=0.0, hi=1.0, bw=0.65):
    """Rellena rect con una rampa de colores guiada por ruido, con tramado."""
    n = len(colors)
    bayer = ((0.125, 0.625), (0.875, 0.375))
    x0, y0, w, h = rect
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            v = noise_a.at(x, y) * bw + noise_b.at(x, y) * (1 - bw)
            t = max(0.0, min(1.0, (v - lo) / (hi - lo))) * (n - 1)
            i = int(t)
            if i < n - 1 and (t - i) > bayer[y & 1][x & 1]:
                i += 1
            s.set_at((x, y), colors[i])


def grass_texture(w, h, seed, dark=1.0, rect=None):
    rng = random.Random(seed)
    s = surf(w, h)
    g = [shade(c, dark) for c in ((58, 134, 62), (74, 156, 66), (92, 176, 70), (116, 198, 82))]
    _noise_ramp_fill(s, rect or (0, 0, w, h), g, Noise(seed, 14), Noise(seed + 5, 5), 0.18, 0.82)
    area = (w * h) // 90
    for _ in range(area):                                   # matas de pasto
        x, y = rng.randrange(1, w - 1), rng.randrange(2, h - 1)
        if s.get_at((x, y))[3] < 200:
            continue
        s.set_at((x, y), shade(g[0], 0.85 * dark))
        s.set_at((x, y - 1), g[1])
        s.set_at((x - 1, y - 1), g[0])
        s.set_at((x + 1, y - 2), g[3])
    for _ in range(area // 3):                              # flores
        x, y = rng.randrange(2, w - 2), rng.randrange(2, h - 2)
        if s.get_at((x, y))[3] < 200:
            continue
        col = rng.choice(((255, 252, 240), (255, 214, 90), (255, 140, 170), (170, 190, 255)))
        s.set_at((x, y), col)
        if rng.random() < 0.5:
            s.set_at((x + 1, y), col)
            s.set_at((x, y + 1), shade(col, 0.82))
    return s


def sand_texture(w, h, seed, rect=None):
    rng = random.Random(seed)
    s = surf(w, h)
    c = [(214, 168, 96), (228, 188, 108), (240, 206, 124), (250, 222, 150)]
    _noise_ramp_fill(s, rect or (0, 0, w, h), c, Noise(seed, 16), Noise(seed + 3, 6), 0.2, 0.8, 0.7)
    for _ in range((w * h) // 40):                          # granos
        x, y = rng.randrange(w), rng.randrange(h)
        if s.get_at((x, y))[3] > 200:
            s.set_at((x, y), rng.choice(((196, 150, 84), (255, 232, 170), (206, 160, 90))))
    for _ in range((w * h) // 900):                         # rizos de arena (arcos)
        x, y = rng.randrange(4, w - 10), rng.randrange(3, h - 3)
        ln = rng.randint(6, 12)
        for i in range(ln):
            yy = y + int(1.2 * math.sin(i / 3.0))
            if 0 <= x + i < w and 0 <= yy < h and s.get_at((x + i, yy))[3] > 200:
                s.set_at((x + i, yy), (198, 152, 86))
                if yy + 1 < h:
                    s.set_at((x + i, yy + 1), (252, 226, 158))
    for _ in range((w * h) // 700):                         # guijarros y conchitas
        x, y = rng.randrange(2, w - 3), rng.randrange(2, h - 3)
        if s.get_at((x, y))[3] < 200:
            continue
        if rng.random() < 0.6:
            R(s, (140, 130, 128), x, y, 2, 1)
            R(s, (186, 178, 172), x, y, 1, 1)
        else:
            R(s, (250, 190, 196), x, y, 2, 1)
            R(s, (255, 232, 232), x, y, 1, 1)
    return s


def mine_texture(w, h, seed, rect=None, base=(164, 114, 70), cell=8, dark=1.0):
    rng = random.Random(seed)
    s = cobble(w, h, rng, cell, shade(base, dark), shade((64, 40, 30), dark), rect=rect)
    t = surf(w, h)
    t.blit(s, (0, 0))
    noise = Noise(seed + 9, 18)
    for y in range(h):                                      # manchas más oscuras
        for x in range(w):
            if rect is not None and not rect(x, y):
                continue
            f = 0.78 + 0.34 * noise.at(x, y)
            c = t.get_at((x, y))
            t.set_at((x, y), (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)), 255))
    for _ in range((w * h) // 70):
        x, y = rng.randrange(w), rng.randrange(h)
        if rect is not None and not rect(x, y):
            continue
        t.set_at((x, y), rng.choice(((200, 150, 96), (120, 76, 50))))
    return t


# ======================================================================
# Tablero (suelo + obstáculos + marca de inicio)
# ======================================================================
def make_board_image(level, board):
    """Devuelve (imagen, tipos). La imagen es un poco más grande que 160x160 para que
    las copas de los árboles sobresalgan; se coloca en (NIX - MARGIN_L, NIY - MARGIN_T)."""
    theme = level.theme
    cw, ch = BOARD_CANVAS
    img = surf(cw, ch)
    ox, oy = MARGIN_L, MARGIN_T
    seed = level.number * 17

    if theme == "farm":
        ground = grass_texture(NBOARD, NBOARD, seed)
    elif theme == "mine":
        ground = mine_texture(NBOARD, NBOARD, seed)
    else:
        ground = sand_texture(NBOARD, NBOARD, seed)
        for y in range(0, 7):                               # arena mojada junto al mar
            k = 0.72 + 0.04 * y
            for x in range(NBOARD):
                c = ground.get_at((x, y))
                ground.set_at((x, y), (min(255, int(c[0] * k)), min(255, int(c[1] * (k + 0.02))), min(255, int(c[2] * (k + 0.06))), 255))

    # cuadrícula casi invisible (tinte alterno) para leer las celdas
    tint = surf(N, N)
    tint.fill((255, 255, 255, 9))
    for y in range(1, GRID + 1):
        for x in range(1, GRID + 1):
            if (x + y) % 2:
                ground.blit(tint, ((x - 1) * N, (GRID - y) * N))
    img.blit(ground, (ox, oy))

    # salida: en granja y playa la celda es agua (se ve la capa animada)
    ex, ey = board.exit
    epx, epy = ox + (ex - 1) * N, oy + (GRID - ey) * N
    if theme == "mine":
        img.blit(P.exit_mine(), (epx, epy))
    else:
        img.fill((0, 0, 0, 0), (epx, epy, N, N))

    sprites = [f() for f in P.OBSTACLES[theme]]
    ordered = sorted(board.obstacles)
    kind_idx = {pos: (i + level.number) % len(sprites) for i, pos in enumerate(ordered)}
    kinds = {pos: P.OBSTACLES[theme][k].__name__ for pos, k in kind_idx.items()}
    shadow = surf(18, 7)
    pygame.draw.ellipse(shadow, (0, 0, 0, 64), (0, 0, 18, 7))
    for pos in sorted(board.obstacles, key=lambda p: -p[1]):     # de atrás hacia adelante
        px, py = ox + (pos[0] - 1) * N, oy + (GRID - pos[1]) * N
        img.blit(shadow, (px - 1, py + N - 5))
        img.blit(sprites[kind_idx[pos]], (px - P.CELL_X, py - P.CELL_Y))

    # marca de inicio: esquinas doradas
    sx, sy = ox + (board.start[0] - 1) * N, oy + (GRID - board.start[1]) * N
    c = (255, 232, 140)
    m = 3                                                      # hacia adentro: el borde del marco no lo tapa
    for ax, ay, dx, dy in ((m, m, 1, 1), (N - 1 - m, m, -1, 1), (m, N - 1 - m, 1, -1), (N - 1 - m, N - 1 - m, -1, -1)):
        for i in range(3):
            img.set_at((sx + ax + dx * i, sy + ay), c)
            img.set_at((sx + ax, sy + ay + dy * i), c)
    return img, kinds


# ======================================================================
# Marco decorativo del tablero (176x176, anillo de 8 px)
# ======================================================================
def torch_points():
    """Centros de las antorchas de la mina, en nativos relativos al marco."""
    S = NFRAME
    return [(4, 4), (S - 4, 4), (4, S - 4), (S - 4, S - 4),
            (S // 2, 4), (S // 2, S - 4), (4, S // 2), (S - 4, S // 2)]


def _ring_points(step, inset):
    S = NFRAME
    pts = []
    for t in range(inset, S - inset + 1, step):
        pts += [(t, inset), (t, S - 1 - inset), (inset, t), (S - 1 - inset, t)]
    return pts


def make_frame(theme):
    rng = random.Random({"farm": 1, "mine": 2, "beach": 3}[theme])
    S = NFRAME
    f = surf(S, S)

    def in_ring(x, y):
        return x < NFR or y < NFR or x >= S - NFR or y >= S - NFR

    if theme == "farm":
        f.fill((18, 52, 34))
        f.fill((0, 0, 0, 0), (NFR, NFR, NBOARD, NBOARD))     # hueco del tablero
        g = ramp((44, 124, 58), 5, dark=0.3, light=1.7)
        pts = _ring_points(3, 4)
        rng.shuffle(pts)
        for cx, cy in sorted(pts, key=lambda p: -(abs(p[0] - S / 2) + abs(p[1] - S / 2))):
            cx += rng.randint(-1, 1)
            cy += rng.randint(-1, 1)
            lit_blob(f, cx, cy, rng.uniform(4.8, 6.4), rng.uniform(4.6, 6), g, wob=0.18, seed=cx + cy)
        for _ in range(420):
            x, y = rng.randrange(S), rng.randrange(S)
            if f.get_at((x, y))[3] > 200 and in_ring(x, y):
                f.set_at((x, y), rng.choice(((255, 140, 170), (255, 244, 170), (255, 255, 255), g[4], g[4], g[3])))
        for _ in range(60):                                  # destellos de flores
            x, y = rng.randrange(S), rng.randrange(S)
            if in_ring(x, y):
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    f.set_at((x + dx, y + dy), (255, 252, 190) if dx == dy == 0 else (255, 244, 150))
    elif theme == "mine":
        f.fill((40, 26, 24))
        f.fill((0, 0, 0, 0), (NFR, NFR, NBOARD, NBOARD))     # hueco del tablero
        base = (112, 70, 50)
        rock = ramp(base, 5, dark=0.34, light=1.45)
        pts = _ring_points(4, 4)
        for cx, cy in sorted(pts, key=lambda p: -(abs(p[0] - S / 2) + abs(p[1] - S / 2))):
            cx += rng.randint(-1, 1)
            cy += rng.randint(-1, 1)
            lit_blob(f, cx, cy, rng.uniform(4.4, 5.8), rng.uniform(4.2, 5.4), rock, wob=0.2, seed=cx * 3 + cy)
        speckle(f, rng, rock[4], rock[0], 160)
        for _ in range(40):                                  # vetas de mineral
            x, y = rng.randrange(S), rng.randrange(S)
            if in_ring(x, y) and f.get_at((x, y))[3] > 200:
                R(f, (240, 150, 60), x, y, 1, 1)
    else:
        f.fill((226, 186, 110))
        f.fill((0, 0, 0, 0), (NFR, NFR, NBOARD, NBOARD))     # hueco del tablero
        sd = ramp((238, 204, 128), 5, dark=0.62, light=1.1)
        pts = _ring_points(4, 4)
        for cx, cy in sorted(pts, key=lambda p: -(abs(p[0] - S / 2) + abs(p[1] - S / 2))):
            lit_blob(f, cx + rng.randint(-1, 1), cy + rng.randint(-1, 1), rng.uniform(4.5, 6), rng.uniform(3.4, 4.6),
                     sd, wob=0.18, seed=cx + cy)
        for _ in range(130):                                 # grama de playa, rocas, conchas
            x, y = rng.randrange(S), rng.randrange(S)
            if not in_ring(x, y):
                continue
            k = rng.random()
            if k < 0.4:
                for dx, h in ((-1, 3), (0, 5), (1, 3)):
                    for yy in range(h):
                        R(f, (96, 176, 96) if yy < h - 1 else (180, 224, 140), x + dx, y - yy, 1, 1)
            elif k < 0.65:
                lit_blob(f, x, y, 2.4, 1.8, ramp((110, 126, 150), 4, dark=0.4, light=1.4))
            elif k < 0.85:
                R(f, (250, 188, 196), x, y, 2, 1)
                R(f, (255, 235, 235), x, y, 1, 1)
            else:
                R(f, (150, 104, 62), x, y, 4, 1)
                R(f, (190, 140, 88), x, y, 2, 1)
    pygame.draw.rect(f, (0, 0, 0, 0), (0, 0, S, S), 1)             # borde exterior libre para el contorno
    f = outline(f, 0.28)
    return f


def mine_beams(f):
    """Antorchas del marco de la mina (se dibujan encima del marco)."""
    for cx, cy in torch_points():
        R(f, (96, 62, 40), cx - 1, cy - 1, 2, 5)
        R(f, (140, 94, 58), cx - 1, cy - 1, 1, 5)
        R(f, (255, 190, 60), cx - 1, cy - 3, 2, 2)
        R(f, (255, 240, 160), cx - 1, cy - 3, 1, 1)
        f.set_at((cx, cy - 4), (255, 110, 40))


# ======================================================================
# Agua animada
# ======================================================================
SEA = dict(shallow=(120, 232, 224), mid=(54, 186, 222), deep=(34, 112, 198), deeper=(26, 84, 168),
           foam=(252, 254, 255))
RIVER = dict(shallow=(138, 214, 238), mid=(76, 170, 226), deep=(52, 122, 206), deeper=(44, 100, 188),
             foam=(240, 250, 255))


def _bfs_from_land(w, h, is_water, limit):
    """Distancia (en píxeles) de cada píxel de agua a la tierra más cercana."""
    INF = limit + 1
    dist = [[INF] * w for _ in range(h)]
    dq = deque()
    for y in range(h):
        for x in range(w):
            if is_water(x, y):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and is_water(nx, ny) and dist[ny][nx] > 1:
                    dist[ny][nx] = 1
                    dq.append((nx, ny))
    while dq:
        x, y = dq.popleft()
        d = dist[y][x]
        if d >= limit:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and is_water(nx, ny) and dist[ny][nx] > d + 1:
                dist[ny][nx] = d + 1
                dq.append((nx, ny))
    return dist


def water_frames(is_water, pal, w=NATIVE_W, h=NATIVE_H, n=4, seed=1, band=18, ripple=1.0):
    """n cuadros de agua (superficies ya ESCALADAS). Solo se pinta donde is_water es True."""
    dist = _bfs_from_land(w, h, is_water, band)
    cells = [(x, y) for y in range(h) for x in range(w) if is_water(x, y)]
    frames = []
    for k in range(n):
        ph = k * (2 * math.pi / n)
        s = surf(w, h)
        for x, y in cells:
            d = dist[y][x]
            t = min(d, band) / band
            if t < 0.22:
                base = pal["shallow"]
            elif t < 0.5:
                base = mix(pal["shallow"], pal["mid"], (t - 0.22) / 0.28)
            elif t < 0.85:
                base = mix(pal["mid"], pal["deep"], (t - 0.5) / 0.35)
            else:
                base = pal["deep"]
            qd = int(t * 5) / 5.0                                 # bandas de color (look pixelado)
            base = mix(pal["shallow"] if qd < 0.3 else base, base, 0.5 + qd * 0.5)
            r = (math.sin((x + y) * 0.62 + ph) + math.sin((x - y) * 0.83 - ph * 1.3)
                 + math.sin(x * 0.27 + ph * 0.5 + y * 0.11)) * ripple
            if r > 2.05:
                base = mix(base, (255, 255, 255), 0.42)
            elif r > 1.75:
                base = mix(base, (255, 255, 255), 0.18)
            elif r < -2.0:
                base = shade(base, 0.86)
            if d <= 4:                                            # espuma en la orilla
                edge = 1.2 + 1.5 * (0.5 + 0.5 * math.sin(x * 0.5 + ph + y * 0.35))
                if d <= edge:
                    base = pal["foam"]
                elif d <= edge + 1 and (x + y) % 2 == 0:
                    base = mix(pal["foam"], base, 0.4)
            s.set_at((x, y), (*base, 255))
        rng = random.Random(seed * 31 + k)
        for _ in range(max(6, len(cells) // 700)):                # destellos
            x, y = rng.choice(cells)
            if dist[y][x] > 4:
                s.set_at((x, y), (255, 255, 255, 255))
                if x + 1 < w and is_water(x + 1, y):
                    s.set_at((x + 1, y), (220, 248, 255, 255))
        frames.append(scaled(s, SCALE))
    return frames


def water_mask_fn(theme):
    """Función is_water(x, y) en nativos de pantalla para granja (río) y playa (mar)."""
    ex = exit_cell_rect()
    if theme == "beach":
        def f(x, y):
            if x >= PANEL_NX and y >= NBY:          # lo que tapa el panel cuenta como tierra
                return False
            return y < NIY or (ex.x - 0 <= x < PANEL_NX and y < ex.bottom)
        return f
    if theme == "farm":
        def f(x, y):
            return ex.x <= x < PANEL_NX and y < ex.bottom
        return f
    return None


# ======================================================================
# Fondos de pantalla (320x226 nativos)
# ======================================================================
def _paste_row(bg, sprite_fn, xs, y, flip=False):
    sp = sprite_fn() if callable(sprite_fn) else sprite_fn
    for x in xs:
        bg.blit(sp, (x, y))


def make_level_background(theme):
    rng = random.Random(7 + len(theme))
    W, H = NATIVE_W, NATIVE_H
    bg = pygame.Surface((W, H))
    if theme == "farm":
        g = grass_texture(W, H, 71, 0.74)
        bg.fill((46, 108, 52))
        bg.blit(g, (0, 0))
        # bosque en el borde superior
        canopy = ramp((54, 136, 62), 5, dark=0.34, light=1.5)
        tmp = surf(W, 26)
        for i, x in enumerate(range(-6, W + 12, 11)):
            lit_blob(tmp, x, 8 + (i % 3) * 3, 10, 9, canopy, wob=0.14, seed=i)
        speckle(tmp, rng, canopy[4], canopy[0], 260)
        bg.blit(tmp, (0, 0))
        # camino de tierra hacia la cabaña
        for y in range(190, H):
            t = (y - 190) / 36.0
            cx = 46 + int(14 * math.sin(t * 2.2))
            wd = int(5 + 7 * t)
            for x in range(cx - wd, cx + wd):
                n = 0.5 + 0.5 * math.sin(x * 1.9 + y * 0.7)
                bg.set_at((x, y), (170, 124, 82) if n > 0.35 else (150, 106, 68))
        bg.blit(P.cabin_sprite(), (3, 188))
        # decorado inferior derecho: huerto, pozo, arbustos, pinos
        for i, x in enumerate((186, 224)):
            bg.blit(P.crops_sprite(), (x, 210))
        bg.blit(P.well_sprite(), (270, 190))
        bg.blit(P.bush_sprite(True, 2), (296, 207))
        pine = P.pine_sprite()
        for x, y in ((190, 192), (300, 192), (254, 200)):
            bg.blit(pine, (x, y))
        bg.blit(P.bush_sprite(True, 5), (240, 208))
        bg.blit(P.ob_oak(), (180, 202))
        # arbustos con flores a los lados
        for y in (60, 120, 160):
            bg.blit(P.bush_sprite(True, y), (0, y))
        for y in (100, 150):
            bg.blit(P.bush_sprite(True, y + 3), (W - 14, y))
    elif theme == "mine":
        bg.fill((24, 16, 18))
        top = lambda x, y: y < 18 or y >= 190 or x < 10 or x >= W - 10
        bg.blit(mine_texture(W, H, 52, rect=top, base=(104, 66, 46), cell=10, dark=0.62), (0, 0))
        for x in range(8, W, 14):                           # estalactitas
            hgt = rng.randint(4, 10)
            poly(bg, (66, 42, 34), [(x - 3, 14), (x + 3, 14), (x, 14 + hgt)])
            poly(bg, (96, 62, 48), [(x - 3, 14), (x, 14), (x, 14 + hgt)])
        bg.blit(P.mine_entrance_sprite(), (3, 188))
        bg.blit(P.minecart_sprite(), (190, 202))
        bg.blit(P.crate_sprite(), (222, 210))
        bg.blit(P.crate_sprite(), (238, 212))
        for y in (219, 223):                                # rieles
            pygame.draw.line(bg, (136, 138, 154), (180, y), (319, y))
        for x in range(182, 320, 8):
            R(bg, (96, 66, 42), x, 218, 3, 7)
        bg.blit(P.ob_crystal(), (276, 198))
        bg.blit(P.ob_copper(), (252, 200))
    else:
        sd = sand_texture(W, H, 91)
        tint = surf(W, H)
        tint.fill((176, 96, 40, 46))
        sd.blit(tint, (0, 0))
        bg.blit(sd, (0, 0))
        bg.fill((36, 112, 198), (0, 0, W, NIY))
        bg.blit(P.cave_sprite(), (3, 188))
        bg.blit(P.palm_big(), (196, 190))
        bg.blit(P.palm_big(), (284, 196))
        bg.blit(P.umbrella_sprite(), (240, 194))
        sh = P.ob_shell()
        bg.blit(sh, (222, 205))
        bg.blit(P.ob_starfish(), (262, 206))
        bg.blit(P.ob_crab(), (178, 204))
        for y in (70, 130, 170):
            bg.blit(P.bush_sprite(False, y), (0, y))
    return bg


def make_menu_background():
    """Ilustración del menú: cielo, montañas, colinas, cabaña, pinos, camino y flores."""
    rng = random.Random(11)
    W, H = NATIVE_W, NATIVE_H
    bg = pygame.Surface((W, H))
    top, bottom = (86, 160, 232), (255, 226, 170)
    for y in range(H):
        t = min(1.0, y / 150)
        bg.fill(mix(top, bottom, t * t * 0.9 + t * 0.1), (0, y, W, 1))
    pygame.draw.circle(bg, (255, 236, 176), (252, 56), 24)
    pygame.draw.circle(bg, (255, 248, 210), (252, 56), 16)
    # montañas con nieve y sombra
    for pts, col in (([(0, 134), (44, 70), (86, 120), (138, 60), (200, 126), (252, 84), (320, 132), (320, 156), (0, 156)], (120, 150, 206)),):
        poly(bg, col, pts)
    for x0, peak in ((44, 70), (138, 60), (252, 84)):
        poly(bg, (236, 244, 255), [(x0 - 8, peak + 12), (x0, peak), (x0 + 8, peak + 12), (x0 + 3, peak + 9), (x0 - 3, peak + 11)])
        poly(bg, (96, 124, 184), [(x0, peak), (x0 + 26, peak + 40), (x0 + 6, peak + 40)])
    # colinas con pasto
    for base, c, amp, ph in ((138, (104, 176, 96), 8, 0.0), (164, (88, 160, 76), 10, 1.7), (190, (72, 144, 62), 6, 3.1)):
        pts = [(0, H)] + [(x, base + int(amp * math.sin(x / 38.0 + ph))) for x in range(0, W + 8, 8)] + [(W, H)]
        poly(bg, c, pts)
    g = grass_texture(W, H, 3)
    for y in range(150, H):
        for x in range(0, W, 1):
            c = g.get_at((x, y))
            if bg.get_at((x, y))[1] > 128 and bg.get_at((x, y))[2] < 120:
                bg.set_at((x, y), c[:3])
    # camino
    for y in range(172, H):
        t = (y - 172) / 54
        cx = 150 + int(30 * math.sin(t * 2.6)) - int(40 * (1 - t))
        wd = int(6 + 22 * t)
        for x in range(cx - wd, cx + wd):
            n = 0.5 + 0.5 * math.sin(x * 1.7 + y * 0.9)
            bg.set_at((x, y), (176, 130, 88) if n > 0.4 else (156, 112, 74))
        R(bg, (122, 84, 56), cx - wd, y, 2, 1)
        R(bg, (122, 84, 56), cx + wd - 2, y, 2, 1)
    bg.blit(P.cabin_sprite(), (34, 134))
    pine = P.pine_sprite()
    for x, y in ((6, 140), (20, 150), (96, 150), (214, 146), (232, 154), (288, 138), (300, 150), (4, 188), (282, 188)):
        bg.blit(pine, (x, y))
    bg.blit(P.ob_oak(), (84, 168))
    bg.blit(P.ob_oak(2), (240, 174))
    for x, y in ((70, 190), (190, 196), (260, 206), (30, 206)):
        bg.blit(P.bush_sprite(True, x), (x, y))
    for _ in range(60):
        x, y = rng.randrange(W), rng.randrange(156, H)
        bg.set_at((x, y), rng.choice(((255, 244, 200), (255, 150, 170), (255, 220, 90))))
    return bg


def make_select_background():
    """Fondo de la pantalla para elegir personaje: atardecer en el campo."""
    W, H = NATIVE_W, NATIVE_H
    bg = pygame.Surface((W, H))
    top, bottom = (112, 118, 212), (255, 196, 140)
    for y in range(H):
        t = min(1.0, y / 140)
        bg.fill(mix(top, bottom, t), (0, y, W, 1))
    pygame.draw.circle(bg, (255, 226, 160), (160, 118), 34)
    pygame.draw.circle(bg, (255, 244, 200), (160, 118), 24)
    for base, c, amp, ph in ((124, (122, 116, 176), 7, 0.4), (146, (96, 132, 118), 9, 1.9), (168, (74, 128, 84), 7, 3.3)):
        pts = [(0, H)] + [(x, base + int(amp * math.sin(x / 34.0 + ph))) for x in range(0, W + 8, 8)] + [(W, H)]
        poly(bg, c, pts)
    g = grass_texture(W, H, 8, 0.85)
    for y in range(170, H):
        for x in range(W):
            bg.set_at((x, y), g.get_at((x, y))[:3])
    pine = P.pine_sprite()
    for x, y in ((8, 150), (30, 160), (270, 152), (296, 158), (250, 164)):
        bg.blit(pine, (x, y))
    return bg


# ======================================================================
# Escena final: mar al atardecer (para la animación de escape)
# ======================================================================
def make_sunset_sky(w=NATIVE_W, h=NATIVE_H, horizon=96):
    sky = pygame.Surface((w, h))
    top, mid, low = (74, 62, 150), (236, 120, 130), (255, 214, 140)
    for y in range(horizon + 1):
        t = y / horizon
        c = mix(top, mid, t * 1.5) if t < 0.66 else mix(mix(top, mid, 1.0), low, (t - 0.66) / 0.34)
        sky.fill(c, (0, y, w, 1))
    rng = random.Random(5)
    for _ in range(34):
        x, y = rng.randrange(w), rng.randrange(0, horizon - 30)
        sky.set_at((x, y), (255, 255, 235))
    pygame.draw.circle(sky, (255, 214, 140), (w // 2 + 20, horizon), 34)
    pygame.draw.circle(sky, (255, 238, 180), (w // 2 + 20, horizon), 25)
    pygame.draw.circle(sky, (255, 252, 224), (w // 2 + 20, horizon), 18)
    return sky
