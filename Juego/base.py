"""
Juego/base.py

"""


class JuegoBase:
    """Clase "molde". Cada juego real hereda de ella y rellena los metodos."""

    # Nombre que se muestra en los menus y en las tablas de experimentos.
    nombre = "Juego base"

    def estado_inicial(self):
        """Devuelve la tupla con el estado en el que empieza la partida."""
        # NotImplementedError = "esta clase hija olvido implementar el metodo".
        raise NotImplementedError

    def es_terminal(self, estado):
        """True si la partida ya termino en este estado, False si continua."""
        raise NotImplementedError

    def utilidad(self, estado):
        """Valor de un estado terminal: +1 gana PNJ, -1 gana persona, 0 empate."""
        raise NotImplementedError

    def es_turno_pnj(self, estado):
        """True si en este estado le toca decidir al PNJ (turnos pares)."""
        raise NotImplementedError

    def acciones_legales(self, estado):
       
        raise NotImplementedError

    def transiciones(self, estado, accion):
    
        raise NotImplementedError

    def aplicar_accion_real(self, estado, accion, rng):
        """
        Para jugar una partida de verdad: lanza el dado con `rng` (un
        random.Random con semilla) y devuelve (nuevo_estado, descripcion),
        donde descripcion es un texto que explica el dado y el efecto.
        """
        raise NotImplementedError

    def puntaje_inmediato(self, estado, accion, es_pnj):
     
        raise NotImplementedError

    def formatear_estado(self, estado):
        raise NotImplementedError