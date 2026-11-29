"""Conjunto de sprites de personajes ya escalados.

Los gráficos en sí se dibujan en characters.py (personajes), props.py
(obstáculos y decorados) y terrain.py (suelos, marcos y fondos).
"""
import pygame

from interfaz import characters as C
from interfaz.gfx import scaled, surf
from interfaz.settings import NATIVE_TILE, SCALE

# Se re-exportan para que otros módulos importen todo desde aquí.
from interfaz.terrain import (make_menu_background, make_select_background, make_sunset_sky,  # noqa: F401
                     NATIVE_W, NATIVE_H)
from interfaz.props import cloud_sprite, boat_sprite  # noqa: F401

SPRITE_W, SPRITE_H = C.W * SCALE, C.H * SCALE      # 48 x 72 px en pantalla


class Sprites:
    """Héroes (2 aventureros x 4 direcciones x 4 cuadros) y enemigos."""

    def __init__(self):
        self.hero_native = C.make_all_heroes()
        self.hero_img = {k: scaled(v) for k, v in self.hero_native.items()}
        self.enemy_native = {"mage": C.make_mage(), "skeleton": C.make_skeleton(),
                             "merman": C.make_merman()}
        self.enemy_img = {k: scaled(v) for k, v in self.enemy_native.items()}
        self.enemy_flip = {k: pygame.transform.flip(v, True, False) for k, v in self.enemy_img.items()}
        self.style = "f"
        size = NATIVE_TILE * SCALE
        self.shadow = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (0, 0, 0, 78), (size // 6, size - 16, size * 2 // 3, 11))

    def set_style(self, style):
        self.style = style

    # --- consultas ------------------------------------------------------
    def hero(self, direction="down", frame=0, style=None):
        return self.hero_img[(style or self.style, direction, frame)]

    def enemy(self, kind, facing=-1):
        """Los enemigos se dibujan mirando a la derecha; facing = -1 los voltea."""
        return self.enemy_img[kind] if facing >= 0 else self.enemy_flip[kind]

    def big(self, key, k, style=None):
        """Sprite ampliado k veces (para tarjetas y menús). key: 'hero' o un enemigo."""
        if key == "hero":
            return scaled(self.hero_native[(style or self.style, "down", 0)], k)
        return scaled(self.enemy_native[key], k)

    def portrait(self, key, k=3, style=None):
        """Recorte de cabeza y torso para el panel lateral."""
        if key == "hero":
            src = self.hero_native[(style or self.style, "down", 0)]
        else:
            src = self.enemy_native[key]
        crop = surf(C.W, 18)
        crop.blit(src, (0, 0))
        return scaled(crop, k)
