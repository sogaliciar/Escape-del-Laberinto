Profundidad_Max=4
Valor_Victoria=1000

def utilidad_term(board, jugador, enemigo, restantes):
  if jugador==enemigo:
    return Valor_Victoria+restantes
  if jugador==board.exit:
    return -Valor_Victoria-restantes
  return None

def evaluacion_est(board, jugador, enemigo):
  distancia_sal=board.manhattan(jugador, board.exit)
  disctancia_cap=board.manhattan(enemigo, jugador)
  return distancia_sal-2*distancia_cap

def max_valor_ab(board, jugador, enemigo, restantes, alfa, beta):
  terminal=utilidad_term(board, jugador, enemigo, restantes)
  if terminal is not None:
    return terminal
  if restantes==0:
    return evaluacion_est(board, jugador, enemigo)
  valor= -float("inf")
  for destino in board.neighbors(enemigo):
    candidato=min_valor_ab(board, jugador, destino, restantes-1, alfa, beta)
    valor=max(valor, candidato)
    if valor>=beta:
      return valor
    alfa=max(alfa, valor)
  return valor

def min_valor_ab(board, jugador, enemigo, restantes, alfa, beta):
  terminal=utilidad_term(board, jugador, enemigo, restantes)
  if terminal is not None:
    return terminal
  if restantes==0:
    return evaluacion_est(board, jugador, enemigo)
  valor=float("inf")
  for destino in board.neighbors(jugador):
    candidato=max_valor_ab(board, destino, enemigo, restantes-1, alfa, beta)
    valor=min(valor, candidato)
    if valor<=alfa:
      return valor
    beta=min(beta, valor)
  return valor

def decision_alfa_beta(board, jugador, enemigo):
  profundidad=Profundidad_Max
  if utilidad_term(board, jugador, enemigo, profundidad) is not None:
    return None
  alfa= -float("inf")
  beta=float("inf")
  mejor_destino=None
  for destino in board.neighbors(enemigo):
    valor=min_valor_ab(board, jugador, destino, profundidad-1, alfa, beta)
    if valor>alfa:
      alfa=valor
      mejor_destino=destino
  return mejor_destino

class MiniMaxAgents:
  def __init__(self, level):
    self.level=level

  def choose_move(self, board, player_pos, enemy_pos):
    return decision_alfa_beta(board, player_pos, enemy_pos)
