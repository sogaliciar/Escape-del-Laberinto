
# Comenzamos contruyendo la base de conocimiento, 
# desde el inicio y partiendo de una base de
# conocimiento vacía.
BC = lambda m: True

def tell(BC, sentence):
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
        # Si no hay más símbolos para asignar, 
        # evaluamos la base de conocimiento y la sentencia alfa
        return BC(modelo) and alfa(modelo)

    P = simbolos.pop()
    resto = simbolos.copy()

    return (comprobar_tv(BC, alfa, resto, extender(P, True, modelo)) and
            comprobar_tv(BC, alfa, resto, extender(P, False, modelo)))

