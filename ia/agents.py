
"""
PUNTO DE ENGANCHE de la IA.

Cada nivel tiene un agente encargado de seleccionar
el movimiento del enemigo.

Nivel 1: A* (costos unitarios y heurística Manhattan).
Nivel 2: Minimax con poda alfa-beta.
Nivel 3: Patrullaje y lógica proposicional.
"""

# Importar el agente A*
from .astar import AStarAgent

# Importar agente Minimax
from .minimax import MiniMaxAgent

# Importar agente basado en conocimiento
from ia.knowledge_base import KnowledgeBasedAgent


class EnemyAgent:

    def __init__(self, level):
        self.level = level

    def choose_move(self, board, player_pos, enemy_pos):
        """
        Devuelve la nueva posición del enemigo
        o None si no se mueve.
        """
        return None


class StillAgent(EnemyAgent):
    """
    Agente de prueba que permanece quieto.
    Se utilizará temporalmente en los niveles 2 y 3.
    """
    pass


# Registro de agentes por nivel
AGENTS = {
    1: AStarAgent,
    2: MiniMaxAgent,
    3: KnowledgeBasedAgent,
}


def make_agent(level):
    """
    Crea el agente correspondiente al nivel.
    """
    return AGENTS[level.number](level)
