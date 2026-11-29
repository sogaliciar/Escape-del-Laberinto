
import unittest

from ia.astar import a_star, AStarAgent
from juego.board import Board
from juego.levels import LEVELS


class TestAStar(unittest.TestCase):

    def setUp(self):
        # Utilizamos el laberinto oficial del nivel 1
        self.level = LEVELS[0]
        self.board = self.level.make_board()

        self.inicio = self.board.enemy_start
        self.objetivo = self.board.start

    def test_encuentra_ruta(self):
        ruta = a_star(
            self.board,
            self.inicio,
            self.objetivo
        )

        self.assertIsNotNone(ruta)
        self.assertEqual(ruta[0], self.inicio)
        self.assertEqual(ruta[-1], self.objetivo)

    def test_ruta_optima(self):
        ruta = a_star(
            self.board,
            self.inicio,
            self.objetivo
        )

        # La ruta óptima del escenario oficial tiene 16 movimientos
        self.assertEqual(len(ruta) - 1, 16)

    def test_no_atraviesa_obstaculos(self):
        ruta = a_star(
            self.board,
            self.inicio,
            self.objetivo
        )

        for posicion in ruta:
            self.assertTrue(self.board.is_free(posicion))

    def test_movimientos_son_adyacentes(self):
        ruta = a_star(
            self.board,
            self.inicio,
            self.objetivo
        )

        for actual, siguiente in zip(ruta, ruta[1:]):
            self.assertIn(
                siguiente,
                self.board.neighbors(actual)
            )

    def test_no_existe_ruta(self):
        # Laberinto donde el jugador y el enemigo
        # están completamente rodeados por obstáculos.
        tablero_bloqueado = Board([
            "#####",
            "#G#P#",
            "#####",
            "#####",
            "#####"
        ])

        ruta = a_star(
            tablero_bloqueado,
            tablero_bloqueado.enemy_start,
            tablero_bloqueado.start
        )

        self.assertIsNone(ruta)

    def test_agente_devuelve_siguiente_movimiento(self):
        agente = AStarAgent(self.level)

        movimiento = agente.choose_move(
            self.board,
            self.objetivo,
            self.inicio
        )

        self.assertEqual(
            movimiento,
            agente.ultima_ruta[1]
        )

        self.assertIn(
            movimiento,
            self.board.neighbors(self.inicio)
        )

    def test_agente_recalcula_ruta(self):
        agente = AStarAgent(self.level)

        # Primera posición del jugador
        agente.choose_move(
            self.board,
            self.objetivo,
            self.inicio
        )

        # El jugador cambia de posición
        nueva_posicion = (2, 1)

        agente.choose_move(
            self.board,
            nueva_posicion,
            self.inicio
        )

        # La nueva ruta debe terminar en la posición actualizada
        self.assertEqual(
            agente.ultima_ruta[-1],
            nueva_posicion
        )


if __name__ == "__main__":
    unittest.main()
