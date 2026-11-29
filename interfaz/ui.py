"""Elementos de interfaz: texto con tipografía pixelada propia, paneles y botones de madera."""
import random

import pygame

from interfaz import pixelfont as PF
from interfaz.gfx import surf, shade, mix
from interfaz.settings import INK, CREAM, GOLD

# Colores de cada escenario (la distribución es igual; cambian los colores).
THEMES = {
    "farm": dict(panel=(158, 108, 64), dark=(98, 62, 36), light=(210, 160, 100),
                 text=(255, 244, 214), accent=(172, 232, 112), banner=(66, 42, 26)),
    "mine": dict(panel=(108, 80, 66), dark=(56, 38, 36), light=(164, 128, 104),
                 text=(255, 238, 208), accent=(255, 192, 96), banner=(30, 20, 22)),
    "beach": dict(panel=(72, 130, 152), dark=(32, 76, 98), light=(134, 192, 208),
                  text=(255, 250, 236), accent=(255, 172, 112), banner=(22, 58, 78)),
    "menu": dict(panel=(158, 108, 64), dark=(98, 62, 36), light=(210, 160, 100),
                 text=(255, 244, 214), accent=GOLD, banner=(66, 42, 26)),
}

# ----------------------------------------------------------------------
# Texto
# ----------------------------------------------------------------------
_TABLE = ((14, 1), (24, 2), (34, 3), (46, 4), (60, 5), (80, 6))
PAD = 2
_text_cache = {}


def scale_for(px):
    for limit, k in _TABLE:
        if px <= limit:
            return k
    return 7


def render_text(s, px, color, outline_color=None, shadow_color=None):
    """Texto con la fuente pixelada: se arma en píxeles nativos y se amplía en enteros."""
    key = (s, px, color, outline_color, shadow_color)
    if key in _text_cache:
        return _text_cache[key]
    k = scale_for(px)
    bold = px >= 46
    mask = PF.native_mask(s, bold)
    w, h = mask.get_size()
    out = surf(w + 2 * PAD, h + 2 * PAD)
    pts = [(x, y) for x in range(w) for y in range(h) if mask.get_at((x, y))[3] > 0]
    pset = set(pts)
    if shadow_color:
        for x, y in pts:
            out.set_at((x + PAD + 1, y + PAD + 1), shadow_color)
    if outline_color:
        for x, y in pts:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (x + dx, y + dy) not in pset:
                        out.set_at((x + dx + PAD, y + dy + PAD), outline_color)
    top = PF.HEAD
    for x, y in pts:
        c = color
        if k >= 3:                                   # leve degradado: parece tallado
            r = y - top
            if r <= 1:
                c = shade(color, 1.14)
            elif r >= 6:
                c = shade(color, 0.84)
        out.set_at((x + PAD, y + PAD), c)
    img = pygame.transform.scale(out, (out.get_width() * k, out.get_height() * k))
    _text_cache[key] = img
    return img


def text_size(s, px):
    k = scale_for(px)
    return PF.text_width(s, k, px >= 46), PF.LINE_H * k


def line_height(px):
    return scale_for(px) * 11 + 2 * scale_for(px)


def draw_text(surface, s, px, color, pos, anchor="topleft", shadow=True, outline=False):
    """Dibuja texto. anchor funciona como en pygame.Rect (center, midleft, topright...)."""
    k = scale_for(px)
    img = render_text(s, px, color,
                      outline_color=INK if outline else None,
                      shadow_color=(*INK, 255) if (shadow and not outline) else None)
    w, h = text_size(s, px)
    rect = pygame.Rect(0, 0, w, h)
    setattr(rect, anchor, pos)
    surface.blit(img, (rect.x - PAD * k, rect.y - PAD * k + (PF.HEAD * 0)))
    return rect


def wrap_text(s, px, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_size(trial, px)[0] <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ----------------------------------------------------------------------
# Madera: tablones con vetas y clavos
# ----------------------------------------------------------------------
_wood_cache = {}


def wood_surface(w, h, base, seed=1, plank=18):
    key = (w, h, base, seed, plank)
    if key in _wood_cache:
        return _wood_cache[key]
    rng = random.Random(seed)
    s = pygame.Surface((w, h))
    s.fill(base)
    dark, light = shade(base, 0.78), shade(base, 1.14)
    y = 0
    while y < h:
        ph = plank + rng.randint(-3, 3)
        tone = rng.choice((0.94, 1.0, 1.05))
        s.fill(shade(base, tone), (0, y, w, ph))
        for _ in range(w // 14):                    # vetas
            gx, gy = rng.randrange(w), y + rng.randrange(2, max(3, ph - 2))
            ln = rng.randint(8, 30)
            pygame.draw.line(s, dark if rng.random() < 0.6 else light, (gx, gy), (gx + ln, gy))
        if rng.random() < 0.5:                       # nudo
            kx, ky = rng.randrange(8, max(9, w - 8)), y + ph // 2
            pygame.draw.ellipse(s, dark, (kx, ky - 3, 9, 6), 2)
        pygame.draw.line(s, shade(base, 0.62), (0, y), (w, y), 2)
        pygame.draw.line(s, light, (0, y + 2), (w, y + 2))
        y += ph
    _wood_cache[key] = s
    return s


def _nail(surface, x, y, light):
    pygame.draw.rect(surface, INK, (x - 4, y - 4, 9, 9))
    pygame.draw.rect(surface, light, (x - 3, y - 3, 6, 6))
    pygame.draw.rect(surface, (255, 255, 255), (x - 3, y - 3, 2, 2))
    pygame.draw.rect(surface, shade(light, 0.6), (x + 1, y + 1, 2, 2))


def draw_panel(surface, rect, theme, seed=3):
    """Panel de madera con marco, vetas y clavos en las esquinas. Devuelve el rect interior."""
    th = THEMES[theme]
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, INK, rect.inflate(8, 8))
    pygame.draw.rect(surface, th["light"], rect.inflate(4, 4))
    pygame.draw.rect(surface, th["dark"], rect)
    inner = rect.inflate(-10, -10)
    surface.blit(wood_surface(inner.w, inner.h, th["panel"], seed), inner.topleft)
    pygame.draw.rect(surface, shade(th["panel"], 0.5), inner, 2)
    pygame.draw.line(surface, th["light"], (inner.x + 2, inner.y + 2), (inner.right - 3, inner.y + 2), 2)
    for cx, cy in ((rect.x + 8, rect.y + 8), (rect.right - 9, rect.y + 8),
                   (rect.x + 8, rect.bottom - 9), (rect.right - 9, rect.bottom - 9)):
        _nail(surface, cx, cy, th["light"])
    return inner


class Button:
    """Botón con aspecto de tabla de madera con clavos."""

    def __init__(self, label, rect, theme="menu", px=30):
        self.label = label
        self.rect = pygame.Rect(rect)
        self.theme = theme
        self.px = px

    def draw(self, surface, active):
        th = THEMES[self.theme]
        r = self.rect
        lift = 0 if active else 4
        base = th["light"] if active else th["panel"]
        body = pygame.Rect(r.x, r.y + (4 - lift), r.w, r.h - 4)
        pygame.draw.rect(surface, INK, r.inflate(8, 8).move(0, 4 - 0))
        pygame.draw.rect(surface, INK, body.inflate(8, 8))
        pygame.draw.rect(surface, th["dark"], body.inflate(4, 4))
        surface.blit(wood_surface(body.w, body.h, base, hash(self.label) & 0xFF, 14), body.topleft)
        pygame.draw.rect(surface, shade(base, 0.55), body, 2)
        pygame.draw.line(surface, (255, 255, 255) if active else th["light"],
                         (body.x + 3, body.y + 3), (body.right - 4, body.y + 3), 2)
        for nx in (body.x + 10, body.right - 11):
            _nail(surface, nx, body.centery, th["light"] if not active else (255, 236, 170))
        color = INK if active else CREAM
        draw_text(surface, self.label, self.px, color, body.center, "center",
                  shadow=not active, outline=False)
        if active:                                    # hojitas de selección
            for sx, d in ((body.left - 28, 1), (body.right + 28, -1)):
                pts = [(sx, body.centery - 10), (sx + 16 * d, body.centery), (sx, body.centery + 10)]
                pygame.draw.polygon(surface, INK, [(p[0] - d, p[1]) for p in pts])
                pygame.draw.polygon(surface, GOLD, pts)

    def hit(self, pos):
        return self.rect.collidepoint(pos)


class ButtonColumn:
    """Lista de botones navegable con teclado y ratón."""

    def __init__(self, buttons):
        self.buttons = buttons
        self.index = 0

    def handle(self, event):
        """Devuelve el índice activado o None."""
        if event.type == pygame.MOUSEMOTION:
            for i, b in enumerate(self.buttons):
                if b.hit(event.pos):
                    self.index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, b in enumerate(self.buttons):
                if b.hit(event.pos):
                    self.index = i
                    return i
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.index = (self.index - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.index = (self.index + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                return self.index
        return None

    def draw(self, surface):
        for i, b in enumerate(self.buttons):
            b.draw(surface, i == self.index)
