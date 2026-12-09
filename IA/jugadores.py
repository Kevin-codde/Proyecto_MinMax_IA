from IA.minimax import decidir_minimax


def jugador_minimax(juego, estado, rng=None, memo=None):
    # Minimax decide si debe maximizar o minimizar segun el turno.
    accion, valor, valores, nodos, tiempo = decidir_minimax(juego, estado, memo)

    info = {
        "valor": valor,
        "valores_acciones": valores,
        "nodos": nodos,
        "tiempo": tiempo
    }

    return accion, info


def jugador_azar(juego, estado, rng, memo=None):
    # Todas las acciones legales tienen la misma probabilidad.
    accion = rng.choice(juego.acciones_legales(estado))
    return accion, None


def jugador_voraz(juego, estado, rng=None, memo=None):
    # Escoge el mayor beneficio inmediato para quien tiene el turno.
    es_pnj = juego.es_turno_pnj(estado)
    mejor_accion = None
    mejor_puntaje = float("-inf")
    valores = []

    for accion in juego.acciones_legales(estado):
        puntaje = juego.puntaje_inmediato(estado, accion, es_pnj)
        valores.append((accion, puntaje))

        # Conserva la primera accion si los puntajes son iguales.
        if puntaje > mejor_puntaje + 1e-9:
            mejor_puntaje = puntaje
            mejor_accion = accion

    return mejor_accion, {"valores_acciones": valores}


JUGADORES = {
    "Minimax": jugador_minimax,
    "Voraz": jugador_voraz,
    "Al Azar": jugador_azar
}
