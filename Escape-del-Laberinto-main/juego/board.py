"""Representación LÓGICA del tablero (no depende de Pygame).

Convención de coordenadas (la del enunciado):
    (x, y) con x, y entre 1 y 10.
    (1, 1)   = esquina inferior izquierda
    (10, 10) = esquina superior derecha

Los algoritmos (A*, minimax, lógica) deben usar solo esta clase.
"""


class Board:
    def __init__(self, rows):
        """rows: lista de 10 cadenas, de ARRIBA hacia ABAJO (como el PDF).
        Símbolos: '.' libre, '#' obstáculo, 'P' jugador, 'G' perseguidor,
        'E' salida."""
        self.size = len(rows)
        assert all(len(r) == self.size for r in rows), "El mapa debe ser cuadrado"
        self.obstacles = set()
        self.start = None
        self.exit = None
        self.enemy_start = None
        for row_index, row in enumerate(rows):
            y = self.size - row_index          # la primera fila es y = 10
            for col_index, ch in enumerate(row):
                x = col_index + 1
                if ch == '#':
                    self.obstacles.add((x, y))
                elif ch == 'P':
                    self.start = (x, y)
                elif ch == 'G':
                    self.enemy_start = (x, y)
                elif ch == 'E':
                    self.exit = (x, y)

    # --- Consultas básicas ---------------------------------------------
    def in_bounds(self, pos):
        x, y = pos
        return 1 <= x <= self.size and 1 <= y <= self.size

    def is_free(self, pos):
        """True si la celda existe y no tiene obstáculo."""
        return self.in_bounds(pos) and pos not in self.obstacles

    def neighbors(self, pos):
        """Celdas libres a las que se puede avanzar (arriba, abajo, izq., der.)."""
        x, y = pos
        candidates = [(x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y)]
        return [c for c in candidates if self.is_free(c)]

    def manhattan(self, a, b):
        """Distancia Manhattan (útil como heurística de A*)."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    # --- Depuración ----------------------------------------------------
    def to_text(self, player=None, enemy=None):
        lines = []
        for y in range(self.size, 0, -1):
            line = ""
            for x in range(1, self.size + 1):
                p = (x, y)
                if p == player:
                    line += "P"
                elif p == enemy:
                    line += "G"
                elif p == self.exit:
                    line += "E"
                elif p in self.obstacles:
                    line += "#"
                else:
                    line += "."
            lines.append(line)
        return "\n".join(lines)
