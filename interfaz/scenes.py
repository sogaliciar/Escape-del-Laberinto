"""Escenas del juego: menú, selección de personaje, nivel y victoria (con animación final).

Cada escena tiene tres métodos: handle_event(event), update(dt), draw(screen).
"""
import math
import random

import pygame

from interfaz import sprites as S
from interfaz import terrain as T
from interfaz import ui
from juego.levels import LEVELS
from juego.session import LevelSession
from interfaz.settings import (WIDTH, HEIGHT, TILE, GRID, BOARD_X, BOARD_Y, INNER_X, INNER_Y,
                      FRAME_PX, PANEL_RECT, MESSAGE_RECT, KEY_TO_DIR, INK, CREAM, GOLD, RED,
                      BLUE, HEROES, DEBUG_KEYS, SCALE)
from interfaz.ui import THEMES, Button, ButtonColumn, draw_text, draw_panel

FEET = 24        # px que el sprite (72 de alto) sobresale por encima de su celda


def _soft_circle(screen, color, pos, radius, alpha):
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(s, (*color, alpha), (radius, radius), radius)
    screen.blit(s, (pos[0] - radius, pos[1] - radius))


def draw_bubble(screen, text, pos, tail="down", px=20):
    """Globo de diálogo con borde. pos = punto al que apunta la colita."""
    w, h = ui.text_size(text, px)
    box = pygame.Rect(0, 0, w + 24, h + 6 + 14)
    box.midbottom = (pos[0], pos[1] - 14) if tail == "down" else (pos[0], pos[1] + box.h + 14)
    pygame.draw.rect(screen, INK, box.inflate(8, 8), border_radius=6)
    pygame.draw.rect(screen, (255, 252, 240), box.inflate(2, 2), border_radius=5)
    cx = max(box.left + 14, min(box.right - 14, pos[0]))
    if tail == "down":
        pts = [(cx - 8, box.bottom), (cx + 8, box.bottom), (pos[0], pos[1])]
        pygame.draw.polygon(screen, INK, [(p[0], p[1] + (1 if i == 2 else 0)) for i, p in enumerate(pts)])
        pygame.draw.polygon(screen, (255, 252, 240), [(cx - 6, box.bottom - 1), (cx + 6, box.bottom - 1), (pos[0], pos[1] - 3)])
    draw_text(screen, text, px, INK, box.center, "center", shadow=False)


# ======================================================================
# Menú principal
# ======================================================================
class MenuScene:
    def __init__(self, game):
        self.game = game
        self.bg = S.scaled(S.make_menu_background())
        self.cloud = S.scaled(S.cloud_sprite())
        self.clouds = [[40.0, 90, 14], [380.0, 120, 9], [700.0, 150, 18], [180.0, 175, 11]]
        sp = game.sprites
        self.hero_f = sp.big("hero", 5, "f")
        self.hero_m = sp.big("hero", 5, "m")
        self.mage = pygame.transform.flip(sp.big("mage", 5), True, False)
        self.t = 0.0
        self.menu = ButtonColumn([Button("Jugar", (350, 300, 260, 62), "menu", 30),
                                  Button("Salir", (350, 384, 260, 62), "menu", 30)])

    def handle_event(self, event):
        choice = self.menu.handle(event)
        if choice == 0:
            self.game.go_select()
        elif choice == 1:
            self.game.running = False

    def update(self, dt):
        self.t += dt
        for c in self.clouds:
            c[0] += c[2] * dt
            if c[0] > WIDTH:
                c[0] = -120

    def draw(self, screen):
        screen.blit(self.bg, (0, 0))
        for x, y, _ in self.clouds:
            screen.blit(self.cloud, (x, y))
        # humo de la chimenea (la cabaña está a la izquierda)
        for i in range(5):
            ph = (self.t * 0.45 + i / 5) % 1
            _soft_circle(screen, (240, 240, 244), (186 + int(9 * math.sin(ph * 6 + i)), 440 - int(ph * 80)),
                         int(5 + ph * 9), int(170 * (1 - ph)))
        # personajes (reposo de 2 cuadros)
        bob = 6 * (int(self.t * 2.5) % 2)
        screen.blit(self.hero_f, (360, 484 - bob))
        screen.blit(self.hero_m, (470, 502 - 6 * (int(self.t * 2.5 + 0.5) % 2)))
        _soft_circle(screen, (190, 90, 255), (830, 470), 46 + int(4 * math.sin(self.t * 3)), 34)
        screen.blit(self.mage, (790, 440 - 6 * (int(self.t * 2.5 + 0.5) % 2)))
        # cartel colgante con el título
        sign = pygame.Rect(150, 62, 660, 190)
        for rx in (sign.x + 90, sign.right - 90):                   # cuerdas
            pygame.draw.rect(screen, INK, (rx - 4, 0, 8, sign.y + 6))
            pygame.draw.rect(screen, (196, 150, 96), (rx - 2, 0, 4, sign.y + 6))
        draw_panel(screen, sign, "menu")
        draw_text(screen, "TRES LABERINTOS", 60, GOLD, (WIDTH // 2, sign.y + 84), "center", outline=True)
        draw_text(screen, "Escapa de la granja a la playa", 24, CREAM, (WIDTH // 2, sign.y + 150), "center")
        self.menu.draw(screen)
        draw_text(screen, "Flechas o ratón: elegir    Enter: aceptar", 20, CREAM, (WIDTH // 2, 652), "center")


# ======================================================================
# Elegir aventurero
# ======================================================================
class SelectScene:
    CARDS = [("f", pygame.Rect(130, 146, 330, 386)), ("m", pygame.Rect(500, 146, 330, 386))]
    BLURB = {"f": ["Sombrero de paja,", "curiosa y valiente."], "m": ["Gorra verde,", "ágil y decidido."]}

    def __init__(self, game):
        self.game = game
        self.bg = S.scaled(S.make_select_background())
        self.t = 0.0
        self.sel = 0 if game.hero_style == "f" else 1
        self.big = {st: {(d, f): S.scaled(game.sprites.hero_native[(st, d, f)], 8)
                         for d in ("down", "right") for f in range(4)} for st in ("f", "m")}
        self.buttons = [Button("Comenzar", (270, 566, 230, 58), "menu", 30),
                        Button("Volver", (560, 566, 230, 58), "menu", 30)]
        self.bidx = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.sel = 0
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.sel = 1
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.confirm()
            elif event.key == pygame.K_ESCAPE:
                self.game.go_menu()
        elif event.type == pygame.MOUSEMOTION:
            for i, b in enumerate(self.buttons):
                if b.hit(event.pos):
                    self.bidx = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (_, r) in enumerate(self.CARDS):
                if r.collidepoint(event.pos):
                    self.sel = i
            if self.buttons[0].hit(event.pos):
                self.confirm()
            elif self.buttons[1].hit(event.pos):
                self.game.go_menu()

    def confirm(self):
        self.game.hero_style = "f" if self.sel == 0 else "m"
        self.game.sprites.set_style(self.game.hero_style)
        self.game.start_game()

    def update(self, dt):
        self.t += dt

    def draw(self, screen):
        screen.blit(self.bg, (0, 0))
        draw_text(screen, "ELIGE A TU AVENTURERO", 46, GOLD, (WIDTH // 2, 52), "center", outline=True)
        draw_text(screen, "Flechas o clic para elegir", 20, CREAM, (WIDTH // 2, 96), "center")
        for i, (style, rect) in enumerate(self.CARDS):
            active = i == self.sel
            r = rect.move(0, -8 if active else 0)
            if active:
                pulse = 6 + int(3 * math.sin(self.t * 5))
                pygame.draw.rect(screen, GOLD, r.inflate(pulse * 2 + 10, pulse * 2 + 10), 4, border_radius=4)
            draw_panel(screen, r, "menu", seed=5 + i)
            # el personaje camina en el lugar cuando está elegido
            frame = int(self.t * 8) % 4 if active else 0
            direction = "right" if (active and int(self.t * 0.6) % 2) else "down"
            img = self.big[style][(direction, frame)]
            bob = 6 * (int(self.t * 3) % 2) if not active else 0
            # sombra
            sh = pygame.Surface((120, 26), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (0, 0, 0, 70), (0, 0, 120, 26))
            screen.blit(sh, (r.centerx - 60, r.y + 236))
            screen.blit(img, (r.centerx - img.get_width() // 2, r.y + 52 - bob))
            draw_text(screen, HEROES[style], 30, GOLD if active else CREAM, (r.centerx, r.y + 292), "center", outline=active)
            for j, line in enumerate(self.BLURB[style]):
                draw_text(screen, line, 20, CREAM, (r.centerx, r.y + 328 + j * 24), "center")
        for i, b in enumerate(self.buttons):
            b.draw(screen, i == self.bidx)


# ======================================================================
# Nivel
# ======================================================================
class LevelScene:
    EXIT_KIND = {"farm": "bridge", "mine": "mine", "beach": "boat"}
    EXIT_TIME = {"bridge": 1.6, "mine": 1.8, "boat": 3.0}
    ENEMY_TURN_DELAY = 0.4

    def __init__(self, game, index):
        self.game = game
        self.index = index
        self.level = LEVELS[index]
        self.hero_name = HEROES[game.hero_style]
        self.session = LevelSession(self.level, self.hero_name)
        self.art = game.get_art(index, self.session.board)
        self.theme = self.level.theme
        self.th = THEMES[self.theme]
        self.t = 0.0
        self.show_coords = False
        self.paused = False
        self.exit_anim = None
        self.over_t = 0.0
        self.msg = "Tu turno: muévete con las flechas o WASD."
        self.enemy_waiting = False
        self.enemy_wait_remaining = 0.0
        th = self.theme
        self.pause_menu = ButtonColumn([Button("Continuar", (320, 258, 320, 58), th, 30),
                                        Button("Reiniciar juego", (320, 336, 320, 58), th, 30),
                                        Button("Menú principal", (320, 414, 320, 58), th, 30)])
        self.over_menu = ButtonColumn([Button("Reintentar", (320, 346, 320, 58), th, 30),
                                       Button("Menú principal", (320, 424, 320, 58), th, 30)])

    # --- entrada --------------------------------------------------------
    def handle_event(self, event):
        if self.exit_anim:
            return
        if self.paused:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.paused = False
                return
            choice = self.pause_menu.handle(event)
            if choice == 0:
                self.paused = False
            elif choice == 1:
                self.game.restart_game()
            elif choice == 2:
                self.game.go_menu()
            return
        if self.session.status == LevelSession.CAPTURED:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.game.restart_game()
                return
            choice = self.over_menu.handle(event)
            if choice == 0:
                self.game.restart_game()           # al perder se vuelve a empezar en el nivel 1
            elif choice == 1:
                self.game.go_menu()
            return
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_p):
            self.paused = True
        elif event.key in KEY_TO_DIR:
            self.move(KEY_TO_DIR[event.key])
        elif event.key == pygame.K_c:
            self.show_coords = not self.show_coords
        elif event.key == pygame.K_r:
            self.game.restart_game()
        elif DEBUG_KEYS and event.key == pygame.K_n:        # atajo de prueba: ganar el nivel
            self.session.player.place(self.session.board.exit)
            self.session.status = LevelSession.WON
        elif DEBUG_KEYS and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
            self.game.debug_jump(event.key - pygame.K_1)

    def move(self, direction):
        s = self.session

        # Evitar movimientos durante las animaciones
        if (s.player.is_moving()
                or s.enemy.is_moving()
                or self.enemy_waiting
                or s.enemy_turn_pending):
            return

        if s.try_player_move(direction):

            if s.status == LevelSession.PLAYING:

                # Programar la espera del enemigo
                self.enemy_waiting = True
                self.enemy_wait_remaining = self.ENEMY_TURN_DELAY

                self.msg = (
                    f"Turno {s.turn}: jugador en {s.player.pos}. "
                    "El mago está preparando su movimiento."
                )

            elif s.status == LevelSession.CAPTURED:
                self.msg = f"¡{s.enemy.name} te atrapó!"

            else:
                self.msg = "¡Llegaste a la salida!"

        else:
            self.msg = "Ahí hay un obstáculo o el borde del mapa."

    # --- lógica visual --------------------------------------------------
    def update(self, dt):
        if self.paused:
            return
        self.t += dt
        s = self.session
        s.player.update(dt)
        s.enemy.update(dt)
                # Esperar a que termine la animación del jugador
        if self.enemy_waiting and not s.player.is_moving():

            self.enemy_wait_remaining -= dt

            # Ejecutar al enemigo cuando termine la espera
            if self.enemy_wait_remaining <= 0:

                self.enemy_waiting = False
                s.play_enemy_turn()

                if s.status == LevelSession.CAPTURED:
                    self.msg = f"¡{s.enemy.name} te atrapó!"
                else:
                    self.msg = "Turno del enemigo completado. Tu turno."
        if s.status == LevelSession.CAPTURED:
            self.over_t += dt
        if s.status == LevelSession.WON and not self.exit_anim and not s.player.is_moving():
            kind = self.EXIT_KIND[self.theme]
            self.exit_anim = {"kind": kind, "t": 0.0, "dur": self.EXIT_TIME[kind]}
        if self.exit_anim:
            self.exit_anim["t"] += dt
            if self.exit_anim["t"] >= self.exit_anim["dur"]:
                self.exit_anim = None
                self.game.level_won(self.index, s.turn)

    # --- dibujo ---------------------------------------------------------
    def cell_px(self, vx, vy):
        return INNER_X + (vx - 1) * TILE, INNER_Y + (GRID - vy) * TILE

    def draw(self, screen):
        a = self.art
        screen.blit(a.bg, (0, 0))
        water = a.water[int(self.t * 3) % len(a.water)] if a.water else None
        if self.theme == "beach":                      # el mar queda detrás del tablero
            screen.blit(a.frame, (BOARD_X, BOARD_Y))
            screen.blit(water, (0, 0))
            screen.blit(a.board_img, a.board_pos)
        else:                                          # el seto/roca del marco tapa un poco el borde
            screen.blit(a.board_img, a.board_pos)
            screen.blit(a.frame, (BOARD_X, BOARD_Y))
            if water:
                screen.blit(water, (0, 0))
        self._draw_exit_prop(screen)
        self._draw_exit_glow(screen)
        self._draw_entities(screen)
        if self.theme == "mine":
            self._draw_mine_lighting(screen)
        if self.exit_anim and self.exit_anim["kind"] == "mine":
            p = min(1.0, self.exit_anim["t"] / self.exit_anim["dur"])
            veil = pygame.Surface((FRAME_PX, FRAME_PX), pygame.SRCALPHA)
            veil.fill((255, 250, 230, int(255 * p * p)))
            screen.blit(veil, (BOARD_X, BOARD_Y))
        if self.show_coords:
            self._draw_coords(screen)
        self._draw_side_panel(screen)
        self._draw_message_bar(screen)
        if self.session.status == LevelSession.CAPTURED and self.over_t > 0.35:
            self._draw_defeat(screen)
        if self.paused:
            self._draw_pause(screen)

    def _boat_offset(self):
        """Posición del barco durante la animación de salida (se aleja hacia el mar)."""
        a = self.exit_anim
        bx, by = self.art.boat_pos
        bob = int(3 * math.sin(self.t * 6))
        if not a or a["kind"] != "boat":
            return bx, by + bob
        t = a["t"]
        sail = max(0.0, t - 0.9) / (a["dur"] - 0.9)
        return bx + int(40 * sail * sail), by + bob - int(320 * sail * sail)

    def _draw_exit_prop(self, screen):
        a = self.art
        if a.bridge:
            screen.blit(a.bridge, a.bridge_pos)
        if a.pier:
            screen.blit(a.pier, a.pier_pos)
            bx, by = self._boat_offset()
            screen.blit(a.boat, (bx, by))

    def _draw_exit_glow(self, screen):
        ex, ey = self.cell_px(*self.session.board.exit)
        pulse = 0.5 + 0.5 * math.sin(self.t * 4)
        glow = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        glow.fill((255, 230, 120, int(26 + 34 * pulse)))
        screen.blit(glow, (ex, ey))
        c = GOLD if int(self.t * 3) % 2 else (255, 255, 255)
        for ax, ay, dx, dy in ((0, 0, 1, 1), (TILE - 1, 0, -1, 1), (0, TILE - 1, 1, -1), (TILE - 1, TILE - 1, -1, -1)):
            pygame.draw.line(screen, INK, (ex + ax, ey + ay + dy * 0), (ex + ax + dx * 14, ey + ay), 5)
            pygame.draw.line(screen, INK, (ex + ax, ey + ay), (ex + ax, ey + ay + dy * 14), 5)
            pygame.draw.line(screen, c, (ex + ax, ey + ay), (ex + ax + dx * 12, ey + ay), 3)
            pygame.draw.line(screen, c, (ex + ax, ey + ay), (ex + ax, ey + ay + dy * 12), 3)

    def _draw_entity(self, screen, key, ent, ring_color, phase):
        bx, by = self.cell_px(ent.vx, ent.vy)
        moving = ent.is_moving()
        bob = int(abs(math.sin(self.t * 14)) * 3) if moving else 3 * (int(self.t * 2.5 + phase) % 2)
        ring = pygame.Rect(bx + 6, by + TILE - 20, TILE - 12, 14)
        pygame.draw.ellipse(screen, ring_color, ring, 2 + (int(self.t * 3) % 2))
        screen.blit(self.game.sprites.shadow, (bx, by))
        if key == "hero":
            img = self.game.sprites.hero(ent.direction, int(self.t * 12) % 4 if moving else 0)
        else:
            img = self.game.sprites.enemy(key, ent.facing)
        screen.blit(img, (bx, by - FEET - bob))

    def _draw_entities(self, screen):
        s = self.session
        order = sorted([("hero", s.player, BLUE, 0.0), (s.enemy.kind, s.enemy, RED, 0.5)],
                       key=lambda e: -e[1].vy)
        for key, ent, color, phase in order:
            if key == "hero" and self.exit_anim:
                self._draw_hero_exit(screen)
            else:
                self._draw_entity(screen, key, ent, color, phase)

    def _draw_hero_exit(self, screen):
        a = self.exit_anim
        sp = self.game.sprites
        p = min(1.0, a["t"] / a["dur"])
        ex, ey = self.cell_px(*self.session.board.exit)
        walk = int(self.t * 12) % 4
        if a["kind"] == "bridge":              # cruza el puente caminando hacia el otro lado
            ox = int(p * TILE * 1.4)
            img = sp.hero("right", walk).copy()
            img.set_alpha(255 if p < 0.65 else int(255 * (1 - (p - 0.65) / 0.35)))
            screen.blit(img, (ex + ox, ey - FEET))
        elif a["kind"] == "mine":              # camina hacia la luz de la salida
            oy = -int(p * TILE * 0.5)
            img = sp.hero("up", walk).copy()
            img.set_alpha(255 if p < 0.6 else int(255 * (1 - (p - 0.6) / 0.4)))
            screen.blit(img, (ex, ey - FEET + oy))
        else:                                  # sube al barco y zarpa
            t = a["t"]
            bx, by = self._boat_offset()
            hop = min(1.0, t / 0.6)
            seat = (bx + 18, by - 4)                              # asiento dentro del barco
            start = (ex, ey - FEET)
            x = start[0] + (seat[0] - start[0]) * hop
            y = start[1] + (seat[1] - start[1]) * hop - math.sin(math.pi * hop) * 26
            img = sp.hero("right", walk if hop < 1 else 0)
            if hop >= 1:                        # sentado: solo se ve de la cintura para arriba
                screen.blit(img, (x, y), (0, 0, img.get_width(), 52))
                # la borda delantera del barco tapa las piernas
                screen.blit(self.art.boat, (bx, by), (0, 14 * SCALE, self.art.boat.get_width(), 10 * SCALE))
            else:
                screen.blit(img, (x, y))

    def _draw_mine_lighting(self, screen):
        a = self.art
        dark = pygame.Surface((FRAME_PX, FRAME_PX), pygame.SRCALPHA)
        dark.fill((8, 4, 6, 172))

        def hole(img, cx, cy):
            dark.blit(img, (cx - BOARD_X - img.get_width() // 2, cy - BOARD_Y - img.get_height() // 2),
                      special_flags=pygame.BLEND_RGBA_SUB)

        p = self.session.player
        px, py = self.cell_px(p.vx, p.vy)
        hole(a.light_player, px + TILE // 2, py + TILE // 2)
        ex, ey = self.cell_px(*self.session.board.exit)
        hole(a.light_exit, ex + TILE // 2, ey + TILE // 2)
        k = int(self.t * 9) % 3
        for tx, ty in a.torches:
            hole(a.light_torch[k], BOARD_X + tx, BOARD_Y + ty)
        screen.blit(dark, (BOARD_X, BOARD_Y))
        # resplandor cálido de las antorchas y del farol del héroe
        for tx, ty in a.torches:
            g = a.glow_torch[k]
            screen.blit(g, (BOARD_X + tx - g.get_width() // 2, BOARD_Y + ty - g.get_height() // 2),
                        special_flags=pygame.BLEND_RGB_ADD)
        g = a.glow_player
        screen.blit(g, (px + TILE // 2 - g.get_width() // 2, py + TILE // 2 - g.get_height() // 2),
                    special_flags=pygame.BLEND_RGB_ADD)
        # destellos de los cristales
        for i, cell in enumerate(a.crystal_cells):
            cx, cy = self.cell_px(*cell)
            ph = (self.t * 1.3 + i * 0.37) % 1
            if ph < 0.5:
                x, y = cx + 14 + (i * 7) % 20, cy - 10 + (i * 11) % 14
                col = (240, 230, 255)
                pygame.draw.line(screen, col, (x - 4, y), (x + 4, y), 2)
                pygame.draw.line(screen, col, (x, y - 4), (x, y + 4), 2)

    def _draw_coords(self, screen):
        for y in range(1, GRID + 1):
            for x in range(1, GRID + 1):
                cx, cy = self.cell_px(x, y)
                draw_text(screen, f"{x},{y}", 14, (255, 255, 255), (cx + 3, cy + 2))

    # --- panel lateral --------------------------------------------------
    def _draw_side_panel(self, screen):
        th, lv, s = self.th, self.level, self.session
        inner = draw_panel(screen, PANEL_RECT, self.theme)
        x0, w = inner.x + 16, inner.w - 32
        top = inner.y

        def divider(y):
            pygame.draw.rect(screen, th["dark"], (x0, y, w, 3))
            pygame.draw.rect(screen, th["light"], (x0, y + 3, w, 1))

        draw_text(screen, f"NIVEL {lv.number}", 40, th["accent"], (x0, top + 4), outline=True)
        draw_text(screen, lv.title, 30, th["text"], (x0, top + 48))
        divider(top + 86)
        draw_text(screen, "PERSONAJES", 20, th["accent"], (x0, top + 92))
        rows = [("hero", self.hero_name, s.player.pos, "Jugador humano", BLUE),
                (lv.enemy_kind, lv.enemy_name, s.enemy.pos, "Agente: " + lv.algorithm, RED)]
        y = top + 118
        for key, name, pos, detail, ring in rows:
            box = pygame.Rect(x0, y, 56, 56)
            pygame.draw.rect(screen, INK, box.inflate(6, 6))
            pygame.draw.rect(screen, th["dark"], box)
            pygame.draw.rect(screen, ring, box, 2)
            port = self.game.sprites.portrait(key, 3)
            screen.blit(port, (box.x + 4, box.y + 3), (0, 0, 48, 50))
            tx = box.right + 12
            draw_text(screen, name, 24, th["text"], (tx, y))
            draw_text(screen, f"{pos[0]},{pos[1]}", 24, th["accent"], (x0 + w, y), "topright")
            lines = ui.wrap_text(detail, 20, x0 + w - tx)
            for i, line in enumerate(lines[:2]):
                draw_text(screen, line, 20, th["text"], (tx, y + 24 + i * 22))
            y += 76
        divider(top + 272)
        draw_text(screen, "OBJETIVO", 20, th["accent"], (x0, top + 278))
        y = top + 304
        for line in ui.wrap_text(lv.goal_text, 20, w)[:2]:
            draw_text(screen, line, 20, th["text"], (x0, y))
            y += 24
        draw_text(screen, f"Salida: {lv.exit_name} {s.board.exit}", 20, th["accent"], (x0, y + 2))
        divider(top + 386)
        box = pygame.Rect(x0, top + 396, w, 44)
        pygame.draw.rect(screen, INK, box.inflate(6, 6))
        pygame.draw.rect(screen, th["dark"], box)
        draw_text(screen, "TURNO", 24, th["text"], (box.x + 14, box.centery), "midleft")
        draw_text(screen, str(s.turn), 40, GOLD, (box.right - 16, box.centery), "midright")
        for i, line in enumerate(("Mover: flechas o WASD", "P: pausa   C: coordenadas", "R: reiniciar el juego")):
            draw_text(screen, line, 20, th["text"], (x0, top + 448 + i * 22), shadow=False)

    def _draw_message_bar(self, screen):
        inner = draw_panel(screen, MESSAGE_RECT, self.theme, seed=11)
        lines = ui.wrap_text(self.msg, 20, inner.w - 28)[:2]
        for i, line in enumerate(lines):
            draw_text(screen, line, 20, self.th["text"], (inner.x + 14, inner.y + 6 + i * 26))

    # --- pantallas superpuestas ------------------------------------------
    def _draw_defeat(self, screen):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((100, 8, 20, 120))
        screen.blit(veil, (0, 0))
        draw_panel(screen, pygame.Rect(230, 150, 500, 360), self.theme)
        draw_text(screen, "¡CAPTURADO!", 56, RED, (WIDTH // 2, 214), "center", outline=True)
        draw_text(screen, f"{self.level.enemy_name} te alcanzó.", 24, self.th["text"], (WIDTH // 2, 274), "center")
        draw_text(screen, "Volverás a empezar en el nivel 1.", 20, self.th["accent"], (WIDTH // 2, 308), "center")
        self.over_menu.draw(screen)

    def _draw_pause(self, screen):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        screen.blit(veil, (0, 0))
        draw_panel(screen, pygame.Rect(230, 150, 500, 380), self.theme)
        draw_text(screen, "PAUSA", 60, GOLD, (WIDTH // 2, 208), "center", outline=True)
        self.pause_menu.draw(screen)


# ======================================================================
# Victoria final: el barco se aleja y los enemigos intentan nadar tras él
# ======================================================================
SUNSET = dict(shallow=(255, 196, 150), mid=(226, 132, 160), deep=(112, 88, 178), deeper=(70, 66, 150),
              foam=(255, 246, 236))
HORIZON = 96


def _final_water_mask(x, y):
    if y < HORIZON:
        return False
    return not _final_land(x, y)


def _final_land(x, y):
    dx, dy = (x + 12) / 58.0, (y - 172) / 58.0
    return dx * dx + dy * dy < 1


class VictoryScene:
    CUT = 10.5          # segundos que dura la animación antes del cartel de victoria

    def __init__(self, game, total_turns):
        self.game = game
        self.total_turns = total_turns
        self.sp = game.sprites
        self.t = 0.0
        self.skipped = False
        sky = S.make_sunset_sky()
        # isla de arena a la izquierda (se pinta sobre el cielo/mar)
        shore = T.surf(T.NATIVE_W, T.NATIVE_H)
        sand = T.sand_texture(T.NATIVE_W, T.NATIVE_H, 14)
        for y in range(T.NATIVE_H):
            for x in range(70):
                if _final_land(x, y):
                    shore.set_at((x, y), sand.get_at((x, y)))
        shore.blit(T.P.ob_searock(), (34, 188))
        shore.blit(T.P.palm_big(), (-4, 140))
        base = pygame.Surface((T.NATIVE_W, T.NATIVE_H))
        base.blit(sky, (0, 0))
        base.fill((90, 70, 160), (0, HORIZON, T.NATIVE_W, T.NATIVE_H - HORIZON))
        self.sea_frames = T.water_frames(_final_water_mask, SUNSET, seed=9, band=26, ripple=1.0)
        self.land = S.scaled(shore)
        self.sky = S.scaled(base)
        self.boat = S.scaled(S.boat_sprite())
        self.hero_sit = self.sp.hero("right", 0)
        rng = random.Random(9)
        self.confetti = [[rng.uniform(0, WIDTH), rng.uniform(-HEIGHT, 0), rng.uniform(40, 120),
                          rng.choice([GOLD, (255, 110, 130), (120, 220, 255), (160, 240, 140)]),
                          rng.randint(5, 9)] for _ in range(90)]
        self.gulls = [[rng.uniform(-200, 0), rng.uniform(40, 150), rng.uniform(50, 90), rng.random() * 6] for _ in range(3)]
        self.bubbles = []
        self.menu = ButtonColumn([Button("Menú principal", (320, 520, 320, 56), "menu", 30),
                                  Button("Salir", (320, 592, 320, 56), "menu", 30)])
        self.enemy_img = {k: self.sp.enemy(k, 1) for k in ("mage", "skeleton", "merman")}
        self.enemy_img_flip = {k: self.sp.enemy(k, -1) for k in ("mage", "skeleton", "merman")}

    # --- entrada --------------------------------------------------------
    def handle_event(self, event):
        if self.t < self.CUT:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE) \
                    or event.type == pygame.MOUSEBUTTONDOWN:
                self.t = self.CUT
            return
        choice = self.menu.handle(event)
        if choice == 0:
            self.game.go_menu()
        elif choice == 1:
            self.game.running = False

    def update(self, dt):
        self.t += dt
        for c in self.confetti:
            if self.t >= self.CUT:
                c[1] += c[2] * dt
                if c[1] > HEIGHT:
                    c[1] = -10
                    c[0] = random.uniform(0, WIDTH)
        for b in self.bubbles:
            b[1] -= 26 * dt
            b[3] -= dt
        self.bubbles = [b for b in self.bubbles if b[3] > 0]

    # --- trayectorias (coordenadas de pantalla) ------------------------------
    def boat_pos(self):
        u = min(1.0, self.t / 9.0)
        x = 190 + 900 * (u ** 1.35)
        y = 340 + 5 * math.sin(self.t * 2.2)
        return x, y

    def _spawn_bubbles(self, x, y, n=1):
        for _ in range(n):
            self.bubbles.append([x + random.uniform(-14, 14), y, random.randint(3, 6), 1.4])

    def _swimmer(self, screen, img, x, water_y, visible_rows, t, flip=False, tilt=0.0, vflip=False):
        """Dibuja un nadador: solo asoma por encima del agua `visible_rows` filas del sprite."""
        h = img.get_height()
        cut = max(0, min(h, int(visible_rows * SCALE)))
        if cut <= 0:
            return
        spr = pygame.transform.flip(img, False, True) if vflip else img
        area = (0, h - cut, img.get_width(), cut) if vflip else (0, 0, img.get_width(), cut)
        bob = int(3 * math.sin(t * 5 + x * 0.05))
        screen.blit(spr, (x - img.get_width() // 2, water_y - cut + bob), area)
        # anillos de agua alrededor
        for i in range(2):
            ph = (t * 1.6 + i * 0.5) % 1
            r = pygame.Rect(0, 0, int(70 + 40 * ph), int(14 + 8 * ph))
            r.center = (x, water_y + 2 + bob)
            pygame.draw.ellipse(screen, (255, 250, 240), r, 2)

    def _draw_gull(self, screen, g, t):
        x = (g[0] + (t * g[2])) % (WIDTH + 300) - 150
        y = g[1] + 12 * math.sin(t * 2 + g[3])
        flap = int(math.sin(t * 9 + g[3]) * 7)
        pygame.draw.lines(screen, (250, 250, 255), False, [(x - 16, y - flap), (x, y + 2), (x + 16, y - flap)], 4)
        pygame.draw.lines(screen, INK, False, [(x - 16, y - flap + 2), (x, y + 4), (x + 16, y - flap + 2)], 1)

    # --- dibujo ---------------------------------------------------------
    def draw(self, screen):
        t = self.t
        screen.blit(self.sky, (0, 0))
        for g in self.gulls:
            self._draw_gull(screen, g, t)
        screen.blit(self.sea_frames[int(t * 3) % 4], (0, 0))
        # reflejo del sol
        rng = random.Random(int(t * 4))
        for i in range(16):
            y = HORIZON * SCALE + 6 + i * 11
            w = 40 - i * 2 + rng.randint(-6, 6)
            x = 500 + rng.randint(-10 - i, 10 + i)
            if w > 4:
                screen.fill((255, 238, 190), (x - w, y, 2 * w, 4))
        screen.blit(self.land, (0, 0))

        self._draw_enemies(screen, t)

        # estela y barco
        bx, by = self.boat_pos()
        if t < self.CUT:
            for i in range(9):
                fx = bx - 10 - i * 22
                fy = by + 66 + (i % 2) * 5
                if fx > -40:
                    pygame.draw.ellipse(screen, (255, 248, 238), (fx, fy, 30 - i * 2, 7), 2)
        screen.blit(self.boat, (bx, by))
        seat_x, seat_y = bx + 24, by - 4 + int(3 * math.sin(t * 5))
        wave = int(8 * math.sin(t * 9)) if 3.0 < t < 5.0 else 0
        screen.blit(self.hero_sit, (seat_x, seat_y), (0, 0, 48, 52))
        if wave:   # saluda con la mano
            pygame.draw.rect(screen, (250, 208, 170), (seat_x + 40, seat_y + 6 + wave, 9, 9))
        screen.blit(self.boat, (bx, by), (0, 14 * SCALE, self.boat.get_width(), 10 * SCALE))

        for b in self.bubbles:
            pygame.draw.circle(screen, (235, 250, 255), (int(b[0]), int(b[1])), b[2], 2)

        if t < self.CUT:
            self._draw_dialogue(screen, t, bx, by)
            draw_text(screen, "Enter: saltar", 20, CREAM, (WIDTH - 24, HEIGHT - 20), "bottomright")
        else:
            self._draw_victory_panel(screen, t - self.CUT)

    # x de cada nadador (px de pantalla); el hombre pez persigue al barco y se queda corto
    def mage_x(self, t):
        return 150 + 62 * (min(t, 6.2) - 0.8)

    def skel_x(self, t):
        return 140 + 52 * (min(t, 5.2) - 1.6)

    def merman_x(self, t):
        if t < 6.0:
            gap = 190 - (t - 2.2) * (100 / 3.8)
            return self.boat_pos_at(t)[0] - gap
        land = self.boat_pos_at(6.0)[0] - 90 + 110
        return land - 22 * min(t - 7.0, 4.0) if t >= 7.0 else None

    def boat_pos_at(self, t):
        u = min(1.0, t / 9.0)
        return 190 + 900 * (u ** 1.35), 340

    def _enemy_state(self, kind, t):
        """(x, y_del_agua, filas_visibles) de cada enemigo según el tiempo, o None si no ha salido."""
        if kind == "mage":
            if t < 0.8:
                return None
            return self.mage_x(t), wy_(168), 15 - max(0.0, t - 5.2) * 8
        if kind == "skeleton":
            if t < 1.6:
                return None
            return self.skel_x(t), wy_(196), 15 - max(0.0, t - 4.4) * 11
        if t < 2.2:
            return None
        return self.merman_x(t) if t < 6.0 else self.boat_pos_at(6.0)[0], wy_(146), 15

    def _draw_enemies(self, screen, t):
        # --- mago: nada con un flotador y se hunde dejando el sombrero flotando
        st = self._enemy_state("mage", t)
        if st:
            x, wyy, rows = st
            if rows > 0:
                self._swimmer(screen, self.enemy_img["mage"], x, wyy, rows, t)
                if rows > 6:                                   # flotador de patito
                    pygame.draw.ellipse(screen, INK, (x - 38, wyy - 14, 76, 28))
                    pygame.draw.ellipse(screen, (255, 214, 70), (x - 35, wyy - 12, 70, 24), 0)
                    pygame.draw.ellipse(screen, (255, 120, 90), (x - 18, wyy - 5, 36, 12))
                if rows < 14 and random.random() < 0.12:
                    self._spawn_bubbles(x, wyy)
            if t > 6.9:                                         # sombrero flotando
                hat_x = self.mage_x(7.0) + 6 * math.sin(t)
                poly = [(hat_x - 20, wyy + 4), (hat_x + 20, wyy + 4), (hat_x + 4, wyy - 26)]
                pygame.draw.polygon(screen, INK, [(p[0], p[1] + 1) for p in poly], 0)
                pygame.draw.polygon(screen, (122, 66, 182), poly)
                pygame.draw.line(screen, (255, 205, 90), (hat_x - 18, wyy), (hat_x + 12, wyy), 3)
        # --- esqueleto: se hunde enseguida; queda el casco de minero flotando
        st = self._enemy_state("skeleton", t)
        if st:
            x, wyy, rows = st
            if rows > 0:
                self._swimmer(screen, self.enemy_img["skeleton"], x, wyy, rows, t)
                if rows < 14 and random.random() < 0.12:
                    self._spawn_bubbles(x, wyy)
            else:
                hx = self.skel_x(6.0)
                hel = pygame.Rect(0, 0, 40, 18)
                hel.center = (hx + 4 * math.sin(t * 1.3), wyy + 2 + int(2 * math.sin(t * 3)))
                pygame.draw.ellipse(screen, INK, hel.inflate(6, 6))
                pygame.draw.ellipse(screen, (236, 176, 56), hel)
                pygame.draw.rect(screen, (255, 250, 200), (hel.centerx - 4, hel.y + 4, 8, 6))
        # --- hombre pez: nada rápido, salta hacia el barco, falla y flota mareado
        st = self._enemy_state("merman", t)
        if st:
            x, wyy, rows = st
            img = self.enemy_img["merman"]
            if t < 6.0:
                self._swimmer(screen, img, x, wyy, rows, t)
                if random.random() < 0.15:
                    self._spawn_bubbles(x - 20, wyy)
            elif t < 7.0:                                       # salto en arco
                u = (t - 6.0)
                mx = self.boat_pos_at(6.0)[0] - 90 + 110 * u
                my = wyy - math.sin(math.pi * u) * 150
                rot = pygame.transform.rotate(img, 40 - 130 * u)
                screen.blit(rot, (mx - rot.get_width() // 2, my - rot.get_height() + 20))
            else:                                               # chapuzón y flota panza arriba
                u = t - 7.0
                mx = self.merman_x(t)
                if u < 0.5:                                      # salpicadura
                    for i in range(8):
                        a = i * math.pi / 4
                        r = 20 + 60 * u
                        pygame.draw.circle(screen, (235, 250, 255), (int(mx + math.cos(a) * r), int(wyy - abs(math.sin(a)) * r)), 6, 2)
                self._swimmer(screen, img, mx, wyy + 8, 12, t, vflip=True)
                for i in range(3):                              # estrellitas de mareo
                    a = t * 4 + i * 2.1
                    sx, sy = mx + math.cos(a) * 36, wyy - 30 + math.sin(a) * 8
                    pygame.draw.polygon(screen, (255, 230, 90), [(sx, sy - 7), (sx + 3, sy - 2), (sx + 8, sy), (sx + 3, sy + 2),
                                                                  (sx, sy + 7), (sx - 3, sy + 2), (sx - 8, sy), (sx - 3, sy - 2)])

    def _draw_dialogue(self, screen, t, bx, by):
        def say(text, who_x, who_y):
            draw_bubble(screen, text, (int(who_x), int(who_y)))

        if 0.3 < t < 2.6:
            say("¡Adiós, malvados!", bx + 50, by - 10)
        st = self._enemy_state("mage", t)
        if st and 2.4 < t < 4.4:
            say("¡Vuelve aquí!", st[0], st[1] - 15 * SCALE - 6)
        if st and 6.0 < t < 8.2 and st[2] <= 4:
            say("¡Glub, glub!", self.mage_x(7.0), st[1] - 44)
        st = self._enemy_state("skeleton", t)
        if st and 3.2 < t < 5.2:
            say("¡No sé nadar!", st[0], st[1] - 15 * SCALE - 6)
        st = self._enemy_state("merman", t)
        if st and 4.2 < t < 6.0:
            say("¡Te atraparé!", st[0], st[1] - 15 * SCALE - 6)
        if st and 7.4 < t < 9.4:
            say("¡Ay, un calambre!", self.merman_x(t), st[1] - 78)
        if 8.6 < t < 10.3:
            bx2, by2 = self.boat_pos()
            if bx2 < WIDTH - 120:
                say("¡Lo logré!", bx2 + 50, by2 - 10)

    def _draw_victory_panel(self, screen, u):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((20, 10, 40, min(120, int(u * 200))))
        screen.blit(veil, (0, 0))
        for x, y, _, color, size in self.confetti:
            screen.fill(color, (x, y, size, size))
        pop = min(1.0, u * 2.2)
        bounce = int(14 * (1 - pop) ** 2 * math.sin(u * 14))
        draw_text(screen, "¡VICTORIA!", 84, GOLD, (WIDTH // 2, 120 + bounce), "center", outline=True)
        draw_text(screen, "Escapaste de los tres laberintos", 30, CREAM, (WIDTH // 2, 214), "center")
        draw_text(screen, "Granja · Mina · Playa", 24, CREAM, (WIDTH // 2, 264), "center")
        draw_text(screen, f"Turnos totales: {self.total_turns}", 30, GOLD, (WIDTH // 2, 330), "center")
        self.menu.draw(screen)


def wy_(n):
    return n * SCALE
