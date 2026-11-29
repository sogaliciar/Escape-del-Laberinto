"""Transición entre escenas: la pantalla se cubre con bloques, aparece una
tarjeta con el nombre del nuevo escenario y luego se descubre el nivel."""
import math
import random

import pygame

from interfaz import ui
from interfaz.settings import WIDTH, HEIGHT, INK, CREAM

BLOCK = 24
COLS = WIDTH // BLOCK
ROWS = HEIGHT // BLOCK + 1
COVER = (20, 16, 32)


def _make_order():
    """Orden de aparición de cada bloque: barrido diagonal con un poco de azar."""
    rng = random.Random(4)
    raw = {}
    for by in range(ROWS):
        for bx in range(COLS):
            raw[(bx, by)] = bx * 0.75 + (ROWS - by) * 1.0 + rng.random() * 9
    lo, hi = min(raw.values()), max(raw.values())
    return {k: (v - lo) / (hi - lo + 1e-6) * 0.999 for k, v in raw.items()}


_ORDER = _make_order()


class Transition:
    OUT, CARD, IN = 0, 1, 2

    def __init__(self, on_swap, sprites, card=None):
        self.on_swap = on_swap          # se llama cuando la pantalla está cubierta
        self.sprites = sprites
        self.card = card                # dict con el texto de la tarjeta (o None)
        self.phase = self.OUT
        self.t = 0.0
        self.clock = 0.0
        self.durations = [0.7, 2.3 if card else 0.15, 0.7]
        self.done = False

    def update(self, dt):
        if self.done:
            return
        self.t += dt
        self.clock += dt
        if self.t >= self.durations[self.phase]:
            self.t = 0.0
            self.phase += 1
            if self.phase == self.CARD:
                self.on_swap()
            elif self.phase > self.IN:
                self.done = True
                self.phase = self.IN

    def _blocks(self, screen, p):
        for (bx, by), order in _ORDER.items():
            if order < p:
                shade = 4 * ((bx + by) % 2)
                color = (COVER[0] + shade, COVER[1] + shade, COVER[2] + shade)
                screen.fill(color, (bx * BLOCK, by * BLOCK, BLOCK, BLOCK))

    def draw(self, screen):
        if self.done:
            return
        if self.phase == self.OUT:
            self._blocks(screen, self.t / self.durations[self.OUT])
        elif self.phase == self.IN:
            self._blocks(screen, 1 - self.t / self.durations[self.IN])
        else:
            screen.fill(COVER)
            if self.card:
                self._draw_card(screen)

    def _draw_card(self, screen):
        c = self.card
        th = ui.THEMES[c["theme"]]
        cx = WIDTH // 2
        ui.draw_text(screen, c["kicker"], 40, th["accent"], (cx, 150), "center", outline=True)
        ui.draw_text(screen, c["title"], 76, ui.CREAM, (cx, 236), "center", outline=True)
        pygame.draw.rect(screen, ui.INK, (cx - 194, 296, 388, 10))
        pygame.draw.rect(screen, th["accent"], (cx - 190, 298, 380, 6))
        for i, line in enumerate(ui.wrap_text(c["story"], 24, 600)):
            ui.draw_text(screen, line, 24, th["text"], (cx, 338 + i * 30), "center")
        bob = 3 * (int(self.clock * 3) % 2) * 2
        screen.blit(self.sprites.big("hero", 6), (cx - 270, 400 - bob))
        screen.blit(pygame.transform.flip(self.sprites.big(c["enemy"], 6), True, False), (cx + 170, 400 - bob))
        ui.draw_text(screen, "VS", 46, ui.GOLD, (cx, 500), "center", outline=True)
