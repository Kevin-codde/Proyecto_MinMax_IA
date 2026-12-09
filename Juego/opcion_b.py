"""
Juego/opcion_b.py  -  OPCION 3: LA GUARIDA DEL DRAGON
======================================================
Juego de 6 turnos entre el PICARO (persona, MIN) y el GUARDIAN (PNJ, MAX).
El Picaro quiere juntar 3 o mas puntos de tesoro sin despertar al dragon
(ruido 3) y sin que lo capturen. El Guardian quiere impedirlo.

MAPA (5 salas):        1 --- 2
                       |     |
                       3 --- 4 --- 5

ESTADO (una tupla de 8 posiciones, inmutable):
    (turno, sala_picaro, sala_guardian, tesoros_disponibles,
     puntos_tesoro, ruido, escondido, capturado)

     posicion 0  turno                1..6 (7 = acabo por tiempo)
     posicion 1  sala_picaro          1..5
     posicion 2  sala_guardian        1..5
     posicion 3  tesoros_disponibles  tupla de 5 booleanos; la posicion i-1
                                      dice si la sala i aun tiene su tesoro
     posicion 4  puntos_tesoro        puntos que ya junto el Picaro (0..5)
     posicion 5  ruido                0..3 (3 = despierta el dragon)
     posicion 6  escondido            True si el Picaro esta escondido
     posicion 7  capturado            True si el Guardian lo atrapo

Estado inicial: (1, 1, 3, (False, True, True, True, True), 0, 0, False, False)

IDEA CLAVE DE DISENO: igual que en la Opcion 1, _aplicar() contiene las
reglas de cada accion UNA sola vez; transiciones() (arbol) y
aplicar_accion_real() (partida real) la reutilizan.
"""

from Juego.base import JuegoBase
from Juego.dados import prob_d6_al_menos, lanzar_d6

# ---------------------------------------------------------------------------
# DATOS DEL MAPA (segun el enunciado)
# ---------------------------------------------------------------------------

# Salas vecinas (a 1 paso). Siempre en orden ascendente (el orden importa
# para el desempate: es el orden de las tablas).
VECINOS = {
    1: (2, 3),
    2: (1, 4),
    3: (1, 4),
    4: (2, 3, 5),
    5: (4,),
}

# Puntos de tesoro de cada sala al inicio. La sala 1 no tiene.
# Total posible = 0 + 2 + 1 + 1 + 1 = 5 (el Picaro necesita >= 3).
TESOROS = {1: 0, 2: 2, 3: 1, 4: 1, 5: 1}

ULTIMO_TURNO = 6          # Despues del turno 6 se acaba la partida.
RUIDO_DESPIERTA = 3       # Con ruido 3 el dragon despierta y gana el Guardian.
TESOROS_PARA_GANAR = 3    # El Picaro necesita >= 3 puntos al final.

# Constantes del jugador VORAZ (decisiones de diseno nuestras, ajustables).
PESO_CAPTURA = 10.0       # Cuanto vale, para el Guardian, 100% de probabilidad de capturar.
PENALIZACION_RUIDO = 1.0  # Castigo (para el Picaro) por cada punto de ruido que quedaria.
PENALIZACION_DRAGON = 10.0  # Castigo extra si la accion deja el ruido en 3 (pierde).


def _calcular_distancias():
    """
    Calcula la distancia MINIMA (en pasos) entre cada par de salas usando
    BFS (busqueda en anchura) desde cada sala. Devuelve un diccionario
    {(origen, destino): pasos}. Se ejecuta una sola vez, al importar el modulo.
    """
    distancias = {}
    for origen in VECINOS:                 # Probamos cada sala como punto de partida.
        distancias[(origen, origen)] = 0   # De una sala a si misma: 0 pasos.
        cola = [origen]                    # Cola del BFS: salas por visitar.
        while cola:
            actual = cola.pop(0)           # Sacamos la primera de la cola (FIFO).
            for vecino in VECINOS[actual]:
                if (origen, vecino) not in distancias:  # Aun no visitada.
                    distancias[(origen, vecino)] = distancias[(origen, actual)] + 1
                    cola.append(vecino)
    return distancias


# Tabla de distancias: DISTANCIAS[(a, b)] = pasos minimos entre la sala a y la b.
DISTANCIAS = _calcular_distancias()

# Salas a EXACTAMENTE 2 pasos (distancia minima = 2). Es lo que permite "Correr".
# Resultado esperado: 1:(4,) 2:(3,5) 3:(2,5) 4:(1,) 5:(2,3)
A_DOS_PASOS = {
    sala: tuple(sorted(otra for otra in VECINOS if DISTANCIAS[(sala, otra)] == 2))
    for sala in VECINOS
}


def _sala_destino(accion):
    """De un texto como 'Caminar a sala 4' saca el numero final (4)."""
    return int(accion.split()[-1])  # split() separa por espacios; [-1] = ultima palabra.


class GuaridaDragon(JuegoBase):
    """Reglas completas de la Opcion 3. Cumple el contrato de JuegoBase."""

    nombre = "Opción 3: La guarida del dragón"

    # ------------------------------------------------------------------
    # Metodos basicos del contrato
    # ------------------------------------------------------------------
    def estado_inicial(self):
        # Picaro en la sala 1, Guardian en la 3, tesoros en las salas 2 a 5.
        tesoros = (False, True, True, True, True)
        return (1, 1, 3, tesoros, 0, 0, False, False)

    def es_terminal(self, estado):
        turno, _, _, _, _, ruido, _, capturado = estado
        if capturado:                    # Lo atraparon.
            return True
        if ruido >= RUIDO_DESPIERTA:     # Desperto el dragon.
            return True
        return turno > ULTIMO_TURNO      # Se acabaron los turnos.

    def utilidad(self, estado):
        # Valor desde el punto de vista del PNJ (Guardian). No hay empates.
        _, _, _, _, puntos, ruido, _, capturado = estado
        if capturado:                    # Captura: gana el Guardian.
            return 1.0
        if ruido >= RUIDO_DESPIERTA:     # Dragon despierto: gana el Guardian.
            return 1.0
        # Turnos agotados: gana el Picaro solo si junto 3 o mas puntos.
        if puntos >= TESOROS_PARA_GANAR:
            return -1.0
        return 1.0

    def es_turno_pnj(self, estado):
        turno = estado[0]
        return turno % 2 == 0  # Turnos pares (2, 4, 6) juega el Guardian.

    def acciones_legales(self, estado):
        if self.es_terminal(estado):
            return []
        _, sala_p, sala_g, _, _, _, _, _ = estado
        acciones = []  # Se llenan EN EL ORDEN DE LA TABLA.
        if self.es_turno_pnj(estado):
            # Tabla del Guardian: 1 Patrullar, 2 Atrapar, 3 Lanzar red, 4 Esperar.
            for sala in VECINOS[sala_g]:                  # 1. Patrullar a cada vecina.
                acciones.append("Patrullar a sala " + str(sala))
            if sala_g == sala_p:                          # 2. Atrapar: misma sala.
                acciones.append("Atrapar")
            if sala_p in VECINOS[sala_g]:                 # 3. Lanzar red: Picaro en vecina.
                acciones.append("Lanzar red")
            acciones.append("Esperar")                    # 4. Siempre legal.
        else:
            # Tabla del Picaro: 1 Caminar, 2 Correr, 3 Esconderse.
            for sala in VECINOS[sala_p]:                  # 1. Caminar a cada vecina.
                acciones.append("Caminar a sala " + str(sala))
            for sala in A_DOS_PASOS[sala_p]:              # 2. Correr a cada sala a 2 pasos.
                acciones.append("Correr a sala " + str(sala))
            acciones.append("Esconderse")                 # 3. Siempre legal.
        return acciones

    # ------------------------------------------------------------------
    # Nucleo de las reglas: ramas de azar + efecto de cada resultado
    # ------------------------------------------------------------------
    def _umbral_captura(self, estado, accion):
        """
        Minimo que debe sacar el d6 para capturar, segun la accion y si el
        Picaro esta escondido:
            Atrapar    : visible 3 o mas  | escondido 5 o mas
            Lanzar red : visible 4 o mas  | escondido solo 6
        """
        escondido = estado[6]
        if accion == "Atrapar":
            return 5 if escondido else 3
        return 6 if escondido else 4  # Lanzar red.

    def _ramas(self, estado, accion):
        """
        Ramas de azar de una accion como [(probabilidad, clave)]:
          - Caminar     : clave True = "el ruido sube" (d6 1 o 2, prob 2/6),
                          clave False = "no sube" (d6 3 a 6, prob 4/6).
          - Atrapar / Lanzar red: clave True = captura, False = falla.
          - Resto de acciones: sin dado, una sola rama (prob 1.0, clave None).
        """
        if accion.startswith("Caminar"):
            # "3 o mas" no hace ruido; el FALLO de ese evento (1 o 2) si lo hace.
            sin_ruido, con_ruido = prob_d6_al_menos(3)  # (4/6, 2/6)
            return [(con_ruido, True), (sin_ruido, False)]
        if accion in ("Atrapar", "Lanzar red"):
            exito, fallo = prob_d6_al_menos(self._umbral_captura(estado, accion))
            return [(exito, True), (fallo, False)]
        return [(1.0, None)]

    def _recoger(self, tesoros, puntos, sala):
        """
        El Picaro llega a `sala`: si aun hay tesoro lo recoge.
        Devuelve (tesoros_nuevos, puntos_nuevos) sin modificar la tupla original.
        """
        if tesoros[sala - 1]:                  # sala-1 porque la tupla empieza en 0.
            puntos = puntos + TESOROS[sala]    # Suma los puntos de esa sala.
            lista = list(tesoros)              # Las tuplas no se editan: copiamos a lista...
            lista[sala - 1] = False            # ...marcamos el tesoro como recogido...
            tesoros = tuple(lista)             # ...y volvemos a tupla.
        return tesoros, puntos

    def _aplicar(self, estado, accion, clave):
        """
        Reglas puras: estado + accion + resultado del dado (clave) -> estado
        siguiente. NO modifica `estado`.
        """
        turno, sala_p, sala_g, tesoros, puntos, ruido, escondido, capturado = estado

        if accion.startswith("Caminar"):
            sala_p = _sala_destino(accion)                       # Se mueve.
            escondido = False                                    # Moverse lo deja visible.
            tesoros, puntos = self._recoger(tesoros, puntos, sala_p)
            if clave:                                            # d6 = 1 o 2.
                ruido = ruido + 1

        elif accion.startswith("Correr"):
            sala_p = _sala_destino(accion)                       # Se mueve 2 pasos.
            escondido = False
            ruido = ruido + 1                                    # Correr SIEMPRE hace ruido.
            # Solo recoge el tesoro de la sala destino (no el de la sala del medio).
            tesoros, puntos = self._recoger(tesoros, puntos, sala_p)

        elif accion == "Esconderse":
            escondido = True                                     # No se mueve.

        elif accion.startswith("Patrullar"):
            sala_g = _sala_destino(accion)                       # El Guardian se mueve.

        elif accion in ("Atrapar", "Lanzar red"):
            if clave:                                            # El d6 alcanzo el umbral.
                capturado = True

        elif accion == "Esperar":
            pass                                                 # No hace nada (solo pasa el turno).

        else:
            raise ValueError("Acción desconocida en Opción 3: " + str(accion))

        return (turno + 1, sala_p, sala_g, tesoros, puntos, ruido, escondido, capturado)

    def transiciones(self, estado, accion):
        """
        Nodo de AZAR: lista de (probabilidad, estado_siguiente), suma = 1.0.
        Ramas que lleguen al mismo estado se agrupan sumando probabilidades.
        """
        agrupadas = {}  # estado_siguiente -> probabilidad acumulada.
        for prob, clave in self._ramas(estado, accion):
            siguiente = self._aplicar(estado, accion, clave)
            agrupadas[siguiente] = agrupadas.get(siguiente, 0.0) + prob
        return [(prob, siguiente) for siguiente, prob in agrupadas.items()]

    def aplicar_accion_real(self, estado, accion, rng):
        """Juega la accion de verdad: lanza el d6 (si hace falta) y aplica las reglas."""
        if accion.startswith("Caminar"):
            dado = lanzar_d6(rng)
            clave = dado <= 2                 # 1 o 2 -> el ruido sube.
        elif accion in ("Atrapar", "Lanzar red"):
            dado = lanzar_d6(rng)
            clave = dado >= self._umbral_captura(estado, accion)
        else:
            dado = None                       # Correr, Esconderse, Patrullar, Esperar.
            clave = None
        nuevo = self._aplicar(estado, accion, clave)
        return nuevo, self._describir(estado, nuevo, accion, dado)

    def _describir(self, antes, despues, accion, dado):
        """Texto que explica que dado salio y que cambio entre `antes` y `despues`."""
        _, _, _, _, pts0, ruido0, _, _ = antes
        _, sala_p1, sala_g1, _, pts1, ruido1, esc1, cap1 = despues

        # Parte 1: el dado.
        if dado is None:
            texto = "Sin dado"
        elif accion.startswith("Caminar"):
            if dado <= 2:
                texto = "d6 = " + str(dado) + " (1 o 2: hace ruido)"
            else:
                texto = "d6 = " + str(dado) + " (3 a 6: sin ruido)"
        else:
            minimo = self._umbral_captura(antes, accion)
            if dado >= minimo:
                texto = "d6 = " + str(dado) + " (necesitaba " + str(minimo) + " o más: acierta)"
            else:
                texto = "d6 = " + str(dado) + " (necesitaba " + str(minimo) + " o más: falla)"

        # Parte 2: los efectos.
        efectos = []
        if accion.startswith("Caminar") or accion.startswith("Correr"):
            efectos.append("el Pícaro va a la sala " + str(sala_p1))
        if accion.startswith("Patrullar"):
            efectos.append("el Guardián va a la sala " + str(sala_g1))
        if accion == "Esconderse" and esc1:
            efectos.append("el Pícaro queda escondido")
        if accion == "Esperar":
            efectos.append("el Guardián espera")
        if pts1 > pts0:
            efectos.append("el Pícaro recoge " + str(pts1 - pts0) + " punto(s) de tesoro")
        if ruido1 > ruido0:
            efectos.append("el ruido sube a " + str(ruido1))
        if cap1:
            efectos.append("¡el Pícaro es capturado!")
        elif accion in ("Atrapar", "Lanzar red"):
            efectos.append("el Pícaro escapa")
        return texto + ": " + "; ".join(efectos)

    # ------------------------------------------------------------------
    # Ayudas para el jugador voraz y para la consola
    # ------------------------------------------------------------------
    def puntaje_inmediato(self, estado, accion, es_pnj):
        """
        Valor ESPERADO e INMEDIATO de la accion para quien la juega.

        GUARDIAN (es_pnj=True): prioriza la probabilidad de capturar; si no
        puede capturar, prefiere quedar lo mas cerca posible del Picaro:
            esperado( PESO_CAPTURA * capturado  -  distancia_al_picaro )

        PICARO (es_pnj=False): prioriza el tesoro que recoge ahora y penaliza
        el ruido (y mucho si dejaria el ruido en 3):
            esperado( tesoro_ganado - PENALIZACION_RUIDO * ruido
                      - PENALIZACION_DRAGON si ruido >= 3 )
        """
        _, _, _, _, pts0, _, _, _ = estado
        total = 0.0
        for prob, siguiente in self.transiciones(estado, accion):
            _, sala_p, sala_g, _, pts1, ruido1, _, capturado = siguiente
            if es_pnj:
                valor = -DISTANCIAS[(sala_g, sala_p)]   # Mas cerca = menos negativo.
                if capturado:
                    valor += PESO_CAPTURA               # Capturar es lo mejor.
            else:
                valor = (pts1 - pts0) - PENALIZACION_RUIDO * ruido1
                if ruido1 >= RUIDO_DESPIERTA:
                    valor -= PENALIZACION_DRAGON        # Despertar al dragon = perder.
            total += prob * valor
        return total

    def formatear_estado(self, estado):
        turno, sala_p, sala_g, tesoros, puntos, ruido, escondido, capturado = estado
        if self.es_terminal(estado):
            cabecera = "Turno " + str(min(turno, ULTIMO_TURNO)) + "/6 (partida terminada)"
        elif self.es_turno_pnj(estado):
            cabecera = "Turno " + str(turno) + "/6 - juega el Guardián (PNJ)"
        else:
            cabecera = "Turno " + str(turno) + "/6 - juega el Pícaro (tú)"
        # Lista de salas que aun tienen tesoro, con sus puntos. Ej: "S2(2) S3(1)".
        restantes = [
            "S" + str(sala) + "(" + str(TESOROS[sala]) + ")"
            for sala in VECINOS if tesoros[sala - 1]
        ]
        texto_tesoros = " ".join(restantes) if restantes else "ninguno"
        vis = "escondido" if escondido else "visible"
        return (
            cabecera + "\n"
            + "  Pícaro   : sala " + str(sala_p) + " (" + vis + ")"
            + " | tesoro: " + str(puntos) + "/" + str(TESOROS_PARA_GANAR)
            + " | ruido: " + str(ruido) + "/" + str(RUIDO_DESPIERTA) + "\n"
            + "  Guardián : sala " + str(sala_g) + "\n"
            + "  Tesoros que quedan en el mapa: " + texto_tesoros
        )
