
"""Reglas de un nivel (turnos, victoria, captura). Sin Pygame.

Orden de cada ronda:
    1. El jugador se mueve una celda.
    2. Si llegó a la salida -> gana.
       Si pisó al enemigo -> pierde.
    3. Se programa el turno del enemigo.
    4. La interfaz espera antes de ejecutar al enemigo.
    5. El enemigo ejecuta su turno (agente).
    6. Si ocupa la celda del jugador -> pierde.
"""

from ia.agents import make_agent
from juego.entities import Player, Enemy


class LevelSession:

    PLAYING, WON, CAPTURED = "playing", "won", "captured"

    def __init__(self, level, hero_name=None):
        self.level = level
        self.board = level.make_board()
        self.agent = make_agent(level)

        self.player = Player(
            hero_name or level.hero_name,
            self.board.start
        )

        self.enemy = Enemy(
            level.enemy_name,
            self.board.enemy_start,
            level.enemy_kind
        )

        self.turn = 0
        self.status = self.PLAYING

        # Indica si el enemigo tiene un movimiento pendiente
        self.enemy_turn_pending = False

    def restart(self):

        self.player.place(self.board.start)
        self.enemy.place(self.board.enemy_start)

        self.turn = 0
        self.status = self.PLAYING

        self.enemy_turn_pending = False

        self.agent = make_agent(self.level)

    def try_player_move(self, direction):
        """
        Intenta mover al jugador.
        Devuelve True si el movimiento fue válido.

        El enemigo no se mueve inmediatamente:
        su turno queda pendiente.
        """

        if self.status != self.PLAYING:
            return False

        if self.enemy_turn_pending:
            return False

        target = (
            self.player.pos[0] + direction[0],
            self.player.pos[1] + direction[1]
        )

        if not self.board.is_free(target):
            return False

        self.player.move_to(target)

        # Incrementar el contador de turnos
        self.turn += 1

        # Comprobar victoria
        if target == self.board.exit:
            self.status = self.WON
            return True

        # Comprobar captura por contacto directo
        if target == self.enemy.pos:
            self.status = self.CAPTURED
            return True

        # Programar el turno del enemigo
        self.enemy_turn_pending = True

        return True

    def play_enemy_turn(self):
        """
        Ejecuta el turno del agente perseguidor.
        La interfaz decide cuándo llamar este método.
        """

        if self.status != self.PLAYING:
            return

        if not self.enemy_turn_pending:
            return

        # El turno pendiente se consume
        self.enemy_turn_pending = False

        self._enemy_turn()

    def _enemy_turn(self):
        """
        Calcula y ejecuta un movimiento del enemigo.
        """

        new_pos = self.agent.choose_move(
            self.board,
            self.player.pos,
            self.enemy.pos
        )

        if (
            new_pos is not None
            and new_pos in self.board.neighbors(self.enemy.pos)
        ):
            self.enemy.move_to(new_pos)

        # Comprobar captura después del movimiento del enemigo
        if self.enemy.pos == self.player.pos:
            self.status = self.CAPTURED
