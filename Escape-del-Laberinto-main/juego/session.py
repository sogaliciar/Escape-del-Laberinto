"""Reglas de un nivel (turnos, victoria, captura). Sin Pygame.

Orden de cada ronda (según el enunciado):
    1. El jugador se mueve una celda.
    2. Si llegó a la salida -> gana.  Si pisó al enemigo -> pierde.
    3. El enemigo ejecuta su turno (agente).
    4. Si el enemigo ocupa la celda del jugador -> pierde.
"""
from ia.agents import make_agent
from juego.entities import Player, Enemy


class LevelSession:
    PLAYING, WON, CAPTURED = "playing", "won", "captured"

    def __init__(self, level, hero_name=None):
        self.level = level
        self.board = level.make_board()
        self.agent = make_agent(level)
        self.player = Player(hero_name or level.hero_name, self.board.start)
        self.enemy = Enemy(level.enemy_name, self.board.enemy_start, level.enemy_kind)
        self.turn = 0
        self.status = self.PLAYING

    def restart(self):
        self.player.place(self.board.start)
        self.enemy.place(self.board.enemy_start)
        self.turn = 0
        self.status = self.PLAYING
        self.agent = make_agent(self.level)

    def try_player_move(self, direction):
        """Intenta mover al jugador. Devuelve True si el movimiento fue válido."""
        if self.status != self.PLAYING:
            return False
        target = (self.player.pos[0] + direction[0], self.player.pos[1] + direction[1])
        if not self.board.is_free(target):
            return False
        self.player.move_to(target)

        if target == self.board.exit:
            self.turn += 1
            self.status = self.WON
            return True
        if target == self.enemy.pos:
            self.turn += 1
            self.status = self.CAPTURED
            return True

        self._enemy_turn()
        self.turn += 1
        return True

    def _enemy_turn(self):
        new_pos = self.agent.choose_move(self.board, self.player.pos, self.enemy.pos)
        if new_pos is not None and new_pos in self.board.neighbors(self.enemy.pos):
            self.enemy.move_to(new_pos)
        if self.enemy.pos == self.player.pos:
            self.status = self.CAPTURED
