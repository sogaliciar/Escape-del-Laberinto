"""Clase principal: ventana, escena actual, transiciones y flujo entre niveles."""
import pygame

from interfaz.art import LevelArt
from juego.levels import LEVELS
from interfaz.scenes import MenuScene, SelectScene, LevelScene, VictoryScene
from interfaz.settings import WIDTH, HEIGHT, FPS
from interfaz.sprites import Sprites
from interfaz.transitions import Transition
from interfaz import ui
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Harvest & Haunts")
        try:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
        except pygame.error:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.hero_style = "f"                       # "f" = aventurera, "m" = aventurero
        self._loading("Preparando los escenarios...")
        self.sprites = Sprites()
        self._art_cache = {}
        for i in range(len(LEVELS)):                # se generan una sola vez al abrir el juego
            self.get_art(i)
        self.transition = None
        self.total_turns = 0
        self.scene = MenuScene(self)

    def _loading(self, text):
        self.screen.fill((38, 26, 30))
        ui.draw_text(self.screen, text, 30, (255, 244, 214), (WIDTH // 2, HEIGHT // 2), "center")
        pygame.display.flip()
        pygame.event.pump()

    # --- recursos -----------------------------------------------------
    def get_art(self, index, board=None):
        """Las imágenes de un nivel se generan una sola vez."""
        if index not in self._art_cache:
            board = board or LEVELS[index].make_board()
            self._art_cache[index] = LevelArt(LEVELS[index], board)
        return self._art_cache[index]

    # --- flujo del juego ----------------------------------------------
    def _card_for(self, index):
        lv = LEVELS[index]
        return {"kicker": f"NIVEL {lv.number}", "title": lv.title, "story": lv.story,
                "theme": lv.theme, "enemy": lv.enemy_kind}

    def _go(self, make_scene, card=None):
        if self.transition:
            return

        def swap():
            self.scene = make_scene()

        self.transition = Transition(swap, self.sprites, card)

    def go_select(self):
        self._go(lambda: SelectScene(self))

    def start_game(self):
        """Empieza (o reinicia) el juego desde el nivel 1."""
        self.total_turns = 0
        self._go(lambda: LevelScene(self, 0), self._card_for(0))

    restart_game = start_game        # al perder o reiniciar siempre se vuelve al nivel 1

    def debug_jump(self, index):
        """Solo para pruebas del equipo (DEBUG_KEYS): salta directamente a un nivel."""
        self._go(lambda: LevelScene(self, index), self._card_for(index))

    def go_menu(self):
        self._go(lambda: MenuScene(self))

    def level_won(self, index, turns):
        self.total_turns += turns
        if index + 1 < len(LEVELS):
            self._go(lambda: LevelScene(self, index + 1), self._card_for(index + 1))
        else:
            self._go(lambda: VictoryScene(self, self.total_turns))

    # --- bucle principal ----------------------------------------------
    def tick(self, dt):
        """Actualiza y dibuja un cuadro (separado de run() para poder probarlo)."""
        self.scene.update(dt)
        if self.transition:
            self.transition.update(dt)
            if self.transition.done:
                self.transition = None
        self.scene.draw(self.screen)
        if self.transition:
            self.transition.draw(self.screen)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif self.transition is None:
                self.scene.handle_event(event)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.handle_events()
            self.tick(dt)
            pygame.display.flip()
        pygame.quit()
