"""Imágenes ya escaladas de un nivel (fondo, marco, tablero, agua, luces)."""
import random

import pygame

from interfaz import props as P
from interfaz import terrain as T
from interfaz.gfx import scaled, surf
from interfaz.settings import GRID, TILE, SCALE, INNER_X, INNER_Y, BOARD_X, BOARD_Y


def make_light(radius, max_alpha, steps=3):
    """Círculo con degradado: sirve para "agujerear" la oscuridad de la mina."""
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -steps):
        a = int(max_alpha * (1 - r / radius) ** 0.7)
        pygame.draw.circle(s, (255, 255, 255, a), (radius, radius), r)
    return s


def make_glow(radius, color, strength):
    """Resplandor cálido (se suma a la imagen con BLEND_RGB_ADD)."""
    s = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -3):
        k = (1 - r / radius) ** 1.6 * strength
        c = tuple(min(255, int(v * k)) for v in color)
        pygame.draw.circle(s, c, (radius, radius), r)
    return s


class LevelArt:
    def __init__(self, level, board):
        theme = level.theme
        self.theme = theme
        self.bg = scaled(T.make_level_background(theme))
        frame = T.make_frame(theme)
        if theme == "mine":
            T.mine_beams(frame)
        self.frame = scaled(frame)
        img, kinds = T.make_board_image(level, board)
        self.board_img = scaled(img)
        self.board_pos = (INNER_X - T.MARGIN_L * SCALE, INNER_Y - T.MARGIN_T * SCALE)
        self.crystal_cells = [p for p, k in kinds.items() if k == "ob_crystal"]

        # agua animada (río de la granja, mar de la playa)
        self.water = None
        mask = T.water_mask_fn(theme)
        if mask:
            self.water = T.water_frames(mask, T.SEA if theme == "beach" else T.RIVER, seed=level.number)

        # salida
        ex = T.exit_cell_rect()
        self.exit_px = (ex.x * SCALE, ex.y * SCALE)
        self.bridge = self.pier = self.boat = None
        if theme == "farm":
            self.bridge = scaled(P.bridge_sprite(32, 16))
            self.bridge_pos = ((ex.x - 4) * SCALE, ex.y * SCALE)
        elif theme == "beach":
            self.pier = scaled(P.pier_sprite(22, 12))
            self.pier_pos = ((ex.x - 6) * SCALE, (ex.y + 3) * SCALE)
            self.boat = scaled(P.boat_sprite())
            self.boat_pos = ((ex.x + 4) * SCALE, (ex.y - 8) * SCALE)

        # iluminación de la mina
        if theme == "mine":
            self.torches = [(x * SCALE, y * SCALE) for x, y in T.torch_points()]
            self.light_player = make_light(170, 160)
            self.light_torch = [make_light(r, 120) for r in (70, 76, 82)]
            self.light_exit = make_light(72, 150)
            self.glow_torch = [make_glow(r, (255, 150, 50), 0.42) for r in (64, 70, 76)]
            self.glow_player = make_glow(96, (255, 170, 80), 0.2)
