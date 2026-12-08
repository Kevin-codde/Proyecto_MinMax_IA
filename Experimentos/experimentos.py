"""
Experimentos/experimentos.py  

"""

import math  # Solo para la raiz cuadrada del error estandar.

from Juego.dados import crear_rng
from IA.minimax import decidir_minimax
from IA.jugadores import JUGADORES

PARTIDAS_EXP2 = 10000   # Cantidad de partidas del Experimento 2.
PARTIDAS_EXP3 = 1000    # Partidas por combinacion en el Experimento 3.


def simular_partida(juego, jugador_pnj, jugador_persona, rng, memo=None):
    estado = juego.estado_inicial()
    while not juego.es_terminal(estado):
        # Segun de quien sea el turno, le pedimos la accion al jugador correcto.
        if juego.es_turno_pnj(estado):
            accion, _ = jugador_pnj(juego, estado, rng, memo)
        else:
            accion, _ = jugador_persona(juego, estado, rng, memo)
        # Ejecutamos la accion lanzando el dado real con el rng.
        estado, _ = juego.aplicar_accion_real(estado, accion, rng)
    return juego.utilidad(estado)


def _contar(resultados):
    """De una lista de resultados (+1, 0, -1) devuelve (victorias_pnj, empates, derrotas_pnj)."""
    gana_pnj = sum(1 for r in resultados if r > 0)
    empates = sum(1 for r in resultados if r == 0)
    gana_persona = sum(1 for r in resultados if r < 0)
    return gana_pnj, empates, gana_persona


# ---------------------------------------------------------------------------
# EXPERIMENTO 1
# ---------------------------------------------------------------------------
def experimento_1(juego):
    """Analiza el estado inicial. Devuelve (V(s0), mejor_primera_accion)."""
    print("\n--- EXPERIMENTO 1: análisis del estado inicial ---")
    estado = juego.estado_inicial()
    print(juego.formatear_estado(estado))

    # Sin memo (None) para recorrer el arbol REAL y reportar los nodos exactos.
    accion, valor, valores, nodos, tiempo = decidir_minimax(juego, estado, None)

    print("\n" + "Primera acción de la persona".ljust(30) + "| Valor esperado (visto desde el PNJ)")
    print("-" * 70)
    for nombre, v in valores:
        marca = "   <-- la mejor para la persona" if nombre == accion else ""
        print(nombre.ljust(30) + "| " + format(v, "+.6f") + marca)
    print("-" * 70)
    print("V(estado inicial) = " + format(valor, "+.6f"))
    print("Nodos recorridos  = " + str(nodos))
    print("Tiempo de cálculo = " + format(tiempo, ".3f") + " s")

    # Interpretacion: V > 0 favorece al PNJ, V < 0 a la persona.
    if valor > 0:
        print("Ventaja: el PNJ (V > 0).")
    elif valor < 0:
        print("Ventaja: la persona (V < 0).")
    else:
        print("El juego está equilibrado (V = 0).")
    print("Le conviene a la persona: " + accion)
    return valor, accion


# ---------------------------------------------------------------------------
# EXPERIMENTO 2
# ---------------------------------------------------------------------------
def experimento_2(juego, valor_inicial, memo):
    
    print("\n--- EXPERIMENTO 2: convergencia (" + str(PARTIDAS_EXP2) + " partidas Minimax vs Minimax) ---")
    jugador = JUGADORES["Minimax"]
    resultados = []
    for semilla in range(PARTIDAS_EXP2):
        rng = crear_rng(semilla)  # Una semilla distinta por partida: 0, 1, 2, ...
        resultados.append(simular_partida(juego, jugador, jugador, rng, memo))

    n = len(resultados)
    gana_pnj, empates, gana_persona = _contar(resultados)
    promedio = sum(resultados) / n
    # Error estandar = desviacion tipica / raiz(n). Mide cuanto "se espera" que
    # el promedio se aleje del valor real solo por suerte de los dados.
    varianza = sum((r - promedio) ** 2 for r in resultados) / n
    error_estandar = math.sqrt(varianza / n)
    diferencia = abs(promedio - valor_inicial)

    print("Victorias PNJ (+1)      : " + str(gana_pnj) + " (" + format(100 * gana_pnj / n, ".2f") + "%)")
    print("Empates (0)             : " + str(empates) + " (" + format(100 * empates / n, ".2f") + "%)")
    print("Victorias persona (-1)  : " + str(gana_persona) + " (" + format(100 * gana_persona / n, ".2f") + "%)")
    print("Promedio experimental   : " + format(promedio, "+.6f"))
    print("V(estado inicial)       : " + format(valor_inicial, "+.6f"))
    print("|Promedio - V(s0)|      : " + format(diferencia, ".6f"))
    print("Error estándar          : " + format(error_estandar, ".6f"))
    if diferencia <= 3 * error_estandar:
        print("Conclusión: la diferencia es menor que 3 errores estándar -> el promedio converge a V(s0).")
    else:
        print("ATENCIÓN: la diferencia supera 3 errores estándar; revisar reglas o minimax.")
    return promedio, error_estandar


# ---------------------------------------------------------------------------
# EXPERIMENTO 3
# ---------------------------------------------------------------------------
def experimento_3(juego, memo):
   
    print("\n--- EXPERIMENTO 3: torneo (" + str(PARTIDAS_EXP3) + " partidas por combinación) ---")
    pnjs = ["Minimax", "Voraz", "Al Azar"]
    personas = ["Al Azar", "Voraz"]

    encabezado = (
        "PNJ".ljust(10) + "| " + "Persona".ljust(10) + "| "
        + "Victorias PNJ".rjust(13) + " | " + "Empates".rjust(8) + " | "
        + "Derrotas PNJ".rjust(12) + " | " + "% victoria PNJ".rjust(14)
    )
    print(encabezado)
    print("-" * len(encabezado))

    filas = []
    combinacion = 0  # Numero de combinacion: sirve para que cada una use semillas distintas.
    for nombre_pnj in pnjs:
        for nombre_persona in personas:
            resultados = []
            for i in range(PARTIDAS_EXP3):
                # Semillas distintas por partida Y por combinacion.
                rng = crear_rng(combinacion * PARTIDAS_EXP3 + i)
                resultados.append(simular_partida(
                    juego, JUGADORES[nombre_pnj], JUGADORES[nombre_persona], rng, memo
                ))
            combinacion += 1

            gana_pnj, empates, derrotas = _contar(resultados)
            porcentaje = 100 * gana_pnj / PARTIDAS_EXP3
            filas.append((nombre_pnj, nombre_persona, gana_pnj, empates, derrotas, porcentaje))
            print(
                nombre_pnj.ljust(10) + "| " + nombre_persona.ljust(10) + "| "
                + str(gana_pnj).rjust(13) + " | " + str(empates).rjust(8) + " | "
                + str(derrotas).rjust(12) + " | " + (format(porcentaje, ".1f") + "%").rjust(14)
            )
    print("-" * len(encabezado))
    return filas


def ejecutar_experimentos(juego):
    """Corre los 3 experimentos seguidos para el juego dado."""
    print("\n" + "=" * 70)
    print(" EXPERIMENTOS - " + juego.nombre)
    print("=" * 70)
    valor, _ = experimento_1(juego)
    # Un solo memo compartido por los experimentos 2 y 3 (todo es del mismo juego).
    memo = {}
    experimento_2(juego, valor, memo)
    experimento_3(juego, memo)