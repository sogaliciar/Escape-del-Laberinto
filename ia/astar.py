
"""
Implementación del algoritmo A* para el nivel 1.

Se utiliza:
- Búsqueda en grafos.
- Costos unitarios.
- Distancia Manhattan como heurística.
- Frontera de prioridad.
"""

import heapq


# Movimientos posibles del agente
MOVIMIENTOS = {
    (0, 1): "arriba",
    (0, -1): "abajo",
    (-1, 0): "izquierda",
    (1, 0): "derecha"
}


# 1. REPRESENTACIÓN DE NODOS

def hacer_nodo(estado, padre, accion, costo_camino, profundidad):
    return {
        "estado": estado,
        "padre": padre,
        "accion": accion,
        "costo_camino": costo_camino,
        "profundidad": profundidad
    }


# 2. EXPANSIÓN DE NODOS

def expandir(nodo, board):
    sucesores = []

    for estado in board.neighbors(nodo["estado"]):

        dx = estado[0] - nodo["estado"][0]
        dy = estado[1] - nodo["estado"][1]

        accion = MOVIMIENTOS[(dx, dy)]

        nuevo_nodo = hacer_nodo(
            estado,
            nodo,
            accion,
            nodo["costo_camino"] + 1,
            nodo["profundidad"] + 1
        )

        sucesores.append(nuevo_nodo)

    return sucesores

# 3. RECONSTRUCCIÓN DE LA SOLUCIÓN

def solucion(nodo):
    camino = [nodo["estado"]]

    while nodo["padre"] is not None:
        nodo = nodo["padre"]
        camino.append(nodo["estado"])

    camino.reverse()

    return camino

# 4. FRONTERA DE PRIORIDAD

class FronteraPrioridad:

    def __init__(self, f_evaluacion):
        self.h_frontera = []
        self.f = f_evaluacion
        self.contador = 0

    def pendientes(self):
        return len(self.h_frontera)

    def get(self):
        prioridad, contador, nodo = heapq.heappop(
            self.h_frontera
        )

        return nodo

    def put(self, nodos):
        for nodo in nodos:

            prioridad = self.f(nodo)

            heapq.heappush(
                self.h_frontera,
                (prioridad, self.contador, nodo)
            )

            self.contador += 1


# 5. FUNCIÓN HEURÍSTICA

def h(nodo, objetivo, board):
    return board.manhattan(
        nodo["estado"],
        objetivo
    )

# 6. FUNCIÓN DE EVALUACIÓN A*

def f_astar(nodo, objetivo, board):
    g = nodo["costo_camino"]

    heuristica = h(
        nodo,
        objetivo,
        board
    )

    return g + heuristica


# 7. BÚSQUEDA A*

def a_star(board, inicio, objetivo):

    # Comprobar que las posiciones sean transitables
    if not board.is_free(inicio):
        return None

    if not board.is_free(objetivo):
        return None

    if inicio == objetivo:
        return [inicio]

    # Crear la frontera utilizando la función f(n)
    frontera = FronteraPrioridad(
        lambda nodo: f_astar(nodo, objetivo, board)
    )

    # Crear el nodo inicial
    nodo_inicial = hacer_nodo(
        inicio,
        None,
        None,
        0,
        0
    )

    frontera.put([nodo_inicial])

    # Registrar el menor costo conocido para cada estado
    mejor_costo = {
        inicio: 0
    }

    cerrado = set()

    # Ciclo principal de búsqueda
    while frontera.pendientes():

        nodo = frontera.get()

        estado = nodo["estado"]

        # Ignorar nodos que ya tienen una ruta mejor conocida
        if nodo["costo_camino"] != mejor_costo.get(estado):
            continue

        # Comprobar si llegamos al objetivo
        if estado == objetivo:
            return solucion(nodo)

        # Evitar expandir estados repetidos
        if estado in cerrado:
            continue

        cerrado.add(estado)

        # Generar los nodos sucesores
        for sucesor in expandir(nodo, board):

            estado_sucesor = sucesor["estado"]

            nuevo_costo = sucesor["costo_camino"]

            # Comprobar si encontramos una ruta de menor costo
            if nuevo_costo < mejor_costo.get(
                estado_sucesor,
                float("inf")
            ):

                mejor_costo[estado_sucesor] = nuevo_costo

                # Permitir reexplorar si se encuentra una ruta mejor
                cerrado.discard(estado_sucesor)

                frontera.put([sucesor])

    # No existe una ruta hacia el objetivo
    return None

# 8. AGENTE PERSEGUIDOR DEL NIVEL 1

class AStarAgent:

    def __init__(self, level):
        self.level = level
        self.ultima_ruta = None

    def choose_move(self, board, player_pos, enemy_pos):

        # Calcular la ruta desde el enemigo hasta el jugador
        self.ultima_ruta = a_star(
            board,
            enemy_pos,
            player_pos
        )

        # No hay ruta o ya estamos en la posición objetivo
        if self.ultima_ruta is None or len(self.ultima_ruta) < 2:
            return None

        # Ejecutar únicamente el siguiente movimiento
        return self.ultima_ruta[1]
