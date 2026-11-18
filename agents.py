"""PUNTO DE ENGANCHE de la IA (etapa 2).

Cada nivel tiene un agente. Por ahora todos se quedan quietos.
Para integrar un algoritmo, crea una clase con el método `choose_move`
que devuelva la celda (x, y) a la que se moverá el enemigo en su turno
(o None para quedarse), y regístrala en AGENTS.

La interfaz NO necesita cambios: solo llama a choose_move().
"""


class EnemyAgent:
    def __init__(self, level):
        self.level = level                   # LevelData (por si hace falta)

    def choose_move(self, board, player_pos, enemy_pos):
        """Devuelve la nueva posición del enemigo o None si no se mueve."""
        return None


class StillAgent(EnemyAgent):
    """Agente de prueba: no hace nada."""


# Etapa 2: sustituir cada StillAgent por el agente real.
#   nivel 1 -> A* (costos unitarios, heurística Manhattan)
#   nivel 2 -> minimax con poda alfa-beta (profundidad 4)
#   nivel 3 -> patrullaje + base de conocimiento (lógica proposicional)
AGENTS = {
    1: StillAgent,
    2: StillAgent,
    3: StillAgent,
}


def make_agent(level):
    return AGENTS[level.number](level)
