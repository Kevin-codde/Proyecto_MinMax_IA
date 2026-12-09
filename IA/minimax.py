"""
IA/minimax.py  -  EXPECTIMINIMAX (55% de la nota)
==================================================
Minimax con nodos de AZAR, exacto y completo:

  - Busqueda hasta el FINAL de la partida (maximo 6 turnos). No hay poda ni
    corte por profundidad, y por eso tampoco hay funcion de evaluacion
    heuristica: los unicos valores que se usan son las utilidades reales
    (+1, 0, -1) de los estados terminales.
  - Tres tipos de nodo:
        MAX    -> juega el PNJ: escoge la accion de MAYOR valor.
        MIN    -> juega la persona: escoge la accion de MENOR valor.
        AZAR   -> resultado del dado: valor = SUMA de  prob * valor_hijo.
  - Esta carpeta (IA/) NO tiene print ni input: solo decide.

El modulo funciona igual para la Opcion 1 y la Opcion 3 porque solo usa los
metodos del contrato JuegoBase (es_terminal, utilidad, es_turno_pnj,
acciones_legales, transiciones).
"""

import time  # Para medir cuanto se demora cada decision del PNJ.

# Tolerancia para comparar valores decimales al DESEMPATAR (ver decidir_minimax).
EPSILON = 1e-9


def evaluar_estado(juego, estado, contador, memo=None):
    """
    Devuelve el valor minimax V(estado), visto desde el PNJ.

    juego    : objeto que cumple JuegoBase (CriptaNigromante o GuaridaDragon).
    estado   : tupla con el estado a evaluar.
    contador : lista de un elemento, [nodos_visitados]. Es una lista (y no un
               entero) para que las llamadas recursivas puedan modificarla.
    memo     : diccionario {estado: valor} o None. Si se entrega, cada estado
               se calcula UNA sola vez (memoizacion). Es valido porque el valor
               exacto V(s) solo depende del estado (el turno va dentro de el).
    """
    contador[0] += 1  # Contamos este nodo (MAX, MIN o terminal).

    # CASO BASE: partida terminada -> el valor es la utilidad (+1, 0 o -1).
    if juego.es_terminal(estado):
        return juego.utilidad(estado)

    # Si ya habiamos calculado este estado, reutilizamos el valor guardado.
    if memo is not None and estado in memo:
        return memo[estado]

    # Si le toca al PNJ el nodo es MAX (busca el mayor); si no, es MIN.
    es_max = juego.es_turno_pnj(estado)
    # El valor inicial es el "peor posible" para que cualquier valor real lo supere.
    mejor = float("-inf") if es_max else float("inf")

    # Recorremos las acciones EN EL ORDEN DE LAS TABLAS.
    for accion in juego.acciones_legales(estado):
        # NODO DE AZAR: promediamos sobre los resultados posibles del dado.
        valor_azar = 0.0
        for prob, sig_estado in juego.transiciones(estado, accion):
            contador[0] += 1  # Contamos cada rama del nodo de azar.
            # Aqui se SUMAN las probabilidades: prob * valor del estado hijo.
            valor_azar += prob * evaluar_estado(juego, sig_estado, contador, memo)

        # NODO MAX / MIN: nos quedamos con el mayor o el menor valor.
        # (Para el VALOR del nodo el orden de los empates no importa.)
        if es_max:
            if valor_azar > mejor:
                mejor = valor_azar
        else:
            if valor_azar < mejor:
                mejor = valor_azar

    # Guardamos el resultado para no recalcularlo si el estado vuelve a aparecer.
    if memo is not None:
        memo[estado] = mejor
    return mejor


def decidir_minimax(juego, estado, memo=None):
    """
    Escoge la mejor accion para quien tiene el turno en `estado`.

    Sirve para el PNJ (maximiza) y para una persona simulada que juega
    optimamente (minimiza): el rol se detecta con juego.es_turno_pnj(estado).

    Devuelve una tupla con 5 datos:
        (mejor_accion, mejor_valor, valores_acciones, nodos, tiempo)
      - valores_acciones : lista [(accion, valor), ...] con TODAS las acciones.
      - nodos            : cantidad de nodos recorridos en esta decision.
      - tiempo           : segundos que tardo.

    DESEMPATE (seccion 7.1.4): "si hay empate entre acciones, escoge la
    primera segun el orden de las tablas". Se logra con dos cosas:
      1) acciones_legales() ya viene en el orden de las tablas.
      2) Solo reemplazamos la mejor accion si la nueva es ESTRICTAMENTE mejor
         (> para MAX, < para MIN). Un empate no la reemplaza, asi que se queda
         la primera.
    Usamos EPSILON porque los valores son decimales (ej. 1/6 + 1/6 ...): dos
    valores que matematicamente son iguales pueden diferir en el ultimo
    decimal (0.5 vs 0.5000000000000001) y eso romperia el desempate.
    """
    inicio = time.perf_counter()   # Arrancamos el cronometro.
    contador = [0]                 # Nodos visitados en esta decision.
    es_max = juego.es_turno_pnj(estado)
    valores_acciones = []          # Aqui guardamos (accion, valor) de cada accion.
    mejor_accion = None
    mejor_valor = float("-inf") if es_max else float("inf")

    for accion in juego.acciones_legales(estado):
        # Nodo de AZAR de esta accion: sumatoria de prob * V(estado_hijo).
        valor = 0.0
        for prob, sig_estado in juego.transiciones(estado, accion):
            contador[0] += 1       # Contamos la rama de azar.
            valor += prob * evaluar_estado(juego, sig_estado, contador, memo)
        valores_acciones.append((accion, valor))

        # Actualizamos solo si es ESTRICTAMENTE mejor (respeta el desempate).
        # La primera accion siempre entra porque mejor_valor parte en -inf / +inf.
        if es_max and valor > mejor_valor + EPSILON:
            mejor_valor = valor
            mejor_accion = accion
        elif (not es_max) and valor < mejor_valor - EPSILON:
            mejor_valor = valor
            mejor_accion = accion

    tiempo = time.perf_counter() - inicio  # Detenemos el cronometro.
    return mejor_accion, mejor_valor, valores_acciones, contador[0], tiempo
