
# Comenzamos contruyendo la base de conocimiento, 
# desde el inicio y partiendo de una base de
# conocimiento vacía.
from collections import deque


BC = lambda m: True

def decir(BC, sentence):
    # Agregamos la sentencia a la base de conocimiento.

    # La función recibe una base de conocimiento y 
    # una nueva sentencia, y devuelve una función 
    # que representa la conjunción de ambas.
    return lambda m: BC(m) and sentence(m)


def extender(p, valor, modelo):
    # Funcion Extender: 
    # 1. Recibe un símbolo proposicional p, un valor booleano valor 
    # y un diccionario modelo.
    # 2. Crea una copia del modelo recibido.
    # 3. Incorpora al nuevo modelo la asignación p = valor.
    # 4. Devuelve el nuevo modelo sin modificar el original.
    nuevo_modelo = modelo.copy()
    nuevo_modelo[p] = valor
    return nuevo_modelo

# BC: función que representa la base de conocimiento.
# alfa: función que representa la sentencia a evaluar.
# simbolos: lista de símbolos proposicionales pendientes de asignar.
# modelo: diccionario que contiene las asignaciones de verdad realizadas.
def comprobar_tv(BC, alfa, simbolos, modelo):
    # Caso base
    if len(simbolos) == 0:
        if BC(modelo):
            return alfa(modelo)
        # Si BC es falsa en este modelo, no es un contraejemplo
        return True
    
    P = simbolos[0]
    resto = simbolos[1:]

    return (comprobar_tv(BC, alfa, resto, extender(P, True, modelo)) and
            comprobar_tv(BC, alfa, resto, extender(P, False, modelo)))


def implicacion_en_tv(BC, alfa, simbolos):
    return comprobar_tv(BC, alfa, list(simbolos), {})

# ===================================================
#      Comienza la implementación del nivel 3
# ===================================================

# Dirección -> desplazamiento (x, y). y crece hacia arriba, 
# como en el tablero.
DIRECCIONES = {
    'norte': (0, 1),
    'sur': (0, -1),
    'este': (1, 0),
    'oeste': (-1, 0),
}

# Función que nos devuelve las coordenadas de una celda vecina,
# según una celda origen y la dirección que le pasemos.
def vecina(celda, d):
    dx, dy = DIRECCIONES[d]
    return (celda[0] + dx, celda[1] + dy)


# Nos devuelve la dirección que debemos tomar, para llegar desde unas
# coordenas origen hacia otras destino.
# Solo se cumple si estamos a una celda de distancia (adyacentes).
def direccion_entre(origen, destino):
    for d in DIRECCIONES:
        if vecina(origen, d) == destino:
            return d
    return None


def ver_jugador(player_pos, enemy_pos):
    # Esta función funge como el sensor del guardián: 
    # solo detecta al jugador si está en una de sus
    # cuatro celdas vecinas. Devuelve {dirección: bool}.
    return {d: vecina(enemy_pos, d) == player_pos for d in DIRECCIONES}


# Dirección del siguiente paso de patrullaje.
# - Si el guardián está en la ruta, debe seguir hacia la siguiente 
# celda del ciclo.
def siguiente_paso_ruta(posicion, ruta):
    if posicion not in ruta:
        return None
    i = ruta.index(posicion)
    return direccion_entre(posicion, ruta[(i + 1) % len(ruta)])


def percepciones_a_hechos(jugador, rastro, ruta):
    # Traduce las percepciones del turno a hechos, es decir 
    # el valor de verdad de J_d, Rastro_d y 
    # Ruta_d para cada dirección.
    hechos = {}
    for d in DIRECCIONES:
        hechos[f'J_{d}'] = jugador[d]
        hechos[f'Rastro_{d}'] = (d == rastro)
        hechos[f'Ruta_{d}'] = (d == ruta)
    return hechos


def regla_percepcion(hechos, simbolos):
    # Convierte el diccionario de hechos en una sentencia lógica, 
    # es decir, en una función lambda m: ...
    # De los hechos, conserva solo los que están en simbolos, 
    # que es la lista de símbolos de la consulta actual.
    relevantes = {s: v for s, v in hechos.items() if s in simbolos}

    # Regresa una función que recibe un modelo m y es verdadera 
    # solo si todos los hechos coinciden con ese modelo. 
    # Lógicamente es una conjunción de literales.
    return lambda m: all(m[s] == v for s, v in relevantes.items())

    # all: hace el ^ (Y lógico) de varias 
    # proposiciones. Regresa True solo si todos los valores son True, 
    # y False en cuanto uno sea False.

def construir_reglas():
    # Aquí construimos las reglas del agente.

    # Devolvemos:
    # - reglas_comunes: R1 ^ R2 (se usan en todas las consultas).
    #  - reglas_mover: {d: R3_d}, la regla que define Mover_d.

    reglas_comunes = lambda m: True

    # R1: Detectado <-> (J_norte v J_sur v J_este v J_oeste)
    reglas_comunes = decir(reglas_comunes, lambda m: (
        m['Detectado'] == any(m[f'J_{d}'] for d in DIRECCIONES)
    ))
    # any hace el v (O lógico) de varias proposiciones a la vez. 
    # Recibe una secuencia de valores y regresa True si al menos 
    # uno es True, o False si todos son False.

    # R2: Persiguiendo <-> (Rastro_norte v Rastro_sur v Rastro_este v Rastro_oeste)
    reglas_comunes = decir(reglas_comunes, lambda m: (
        m['Persiguiendo'] == any(m[f'Rastro_{d}'] for d in DIRECCIONES)
    ))

    # R3: Mover_d <-> J_d v (not Detectado ^ Persiguiendo ^ Rastro_d)
    #                     v (not Detectado ^ not Persiguiendo ^ Ruta_d)
    reglas_mover = {}
    for d in DIRECCIONES:
        reglas_mover[d] = lambda m, d=d: (
            m[f'Mover_{d}'] == (
                m[f'J_{d}']
                or (not m['Detectado'] and m['Persiguiendo'] and m[f'Rastro_{d}'])
                or (not m['Detectado'] and not m['Persiguiendo'] and m[f'Ruta_{d}'])
            )
        )
    return reglas_comunes, reglas_mover


def simbolos_consulta(d):
    
    # Todos los símbolos del agente = 50
    # Jugador visto ahora -> J_norte, J_sur, J_este, J_oeste
    # Rastro -> Rastro_norte, Rastro_sur, Rastro_este, Rastro_oeste
    # Ruta -> Ruta_norte, Ruta_sur, Ruta_este, Ruta_oeste
    # Derivados -> Detectado, Persiguiendo
    # Acciones -> Mover_norte, Mover_sur, Mover_este, Mover_oeste

    # Símbolos de una consulta: 12
    # Para decidir si BC -> Mover_norte, la BC solo tiene tres reglas: R1 ∧ R2 ∧ R3_norte
    
    # Símbolos necesarios para decidir Mover_d (12 en lugar de 18).
    # Ruta y Mover de las otras direcciones no aparecen en R1, R2 ni R3_d,
    # así que no hace falta enumerarlos (2^12 = 4096 modelos en vez de 2^18).

    return (
        [f'J_{x}' for x in DIRECCIONES] +
        [f'Rastro_{x}' for x in DIRECCIONES] +
        [f'Ruta_{d}', 'Detectado', 'Persiguiendo', f'Mover_{d}']
    )


class KnowledgeBasedAgent:
    # Guardián del nivel 3: patrulla, persigue y captura con lógica proposicional.

    def __init__(self, level):
        self.level = level
        self.ruta = list(level.patrol)

        # Las reglas se construyen una sola vez
        self.reglas_comunes, self.reglas_mover = construir_reglas()

        # Memoria: dirección (desde la posición actual) donde vio al jugador
        # al final de su turno anterior, o None.
        self.rastro = None

        # Registro por turno (útil para el reporte y el reto final)
        self.historial = []

    def choose_move(self, board, player_pos, enemy_pos):
        # 1. Percibir
        jugador = ver_jugador(player_pos, enemy_pos)
        ruta = siguiente_paso_ruta(enemy_pos, self.ruta)
        hechos = percepciones_a_hechos(jugador, self.rastro, ruta)

        # 2 y 3. Actualizar BC e inferir: buscar la acción Mover_d tal que
        #        BC -> Mover_d. Las percepciones de turnos anteriores no se
        #        acumulan porque el jugador se mueve; lo que sí se conserva
        #        es el rastro.
        accion = None
        for d in DIRECCIONES:
            simbolos = simbolos_consulta(d)

            BC = decir(self.reglas_comunes, self.reglas_mover[d])
            BC = decir(BC, regla_percepcion(hechos, simbolos))

            alfa = lambda m, d=d: m[f'Mover_{d}']
            if implicacion_en_tv(BC, alfa, simbolos):
                accion = d
                break

        # 4. Actuar
        destino = enemy_pos
        if accion is not None and board.is_free(vecina(enemy_pos, accion)):
            destino = vecina(enemy_pos, accion)

        # 5. Percibir al terminar el movimiento: si ve al jugador desde su
        #    nueva celda, lo recuerda para el siguiente turno.
        vista = ver_jugador(player_pos, destino)
        rastro_anterior = self.rastro
        self.rastro = next((d for d, v in vista.items() if v), None)

        n = len(simbolos_consulta('norte'))
        self.historial.append({
            'posicion': enemy_pos,
            'percepcion': [d for d, v in jugador.items() if v],
            'rastro': rastro_anterior,
            'accion': accion,
            'rastro_nuevo': self.rastro,
            'simbolos': n,
            'modelos_posibles': 2 ** n,
        })

        return destino if destino != enemy_pos else None