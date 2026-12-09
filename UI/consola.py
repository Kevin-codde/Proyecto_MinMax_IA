"""
UI/consola.py  -  INTERACCION CON EL USUARIO
=============================================
Aqui (y solo aqui, junto con Experimentos) se usan print() e input().
Esta capa NO contiene reglas del juego ni logica de IA: solo pregunta,
muestra y llama a las otras capas.

Funciones:
    pedir_opcion      : lee del teclado y valida.
    pedir_semilla     : pide la semilla de los dados (o genera una).
    jugar_partida     : partida completa Persona vs PNJ Minimax.
    menu_juego        : submenu de un juego (jugar o experimentos).
    menu_principal    : menu inicial (escoger Opcion 1 u Opcion 3).
"""

from Juego.dados import crear_rng, generar_semilla_aleatoria
from IA.jugadores import jugador_minimax
from Experimentos.experimentos import ejecutar_experimentos

LINEA = "=" * 66      # Linea gruesa para separar secciones.
LINEA_FINA = "-" * 66  # Linea fina para separar turnos.


def pedir_opcion(mensaje, opciones_validas):
    """
    Pregunta hasta que el usuario escriba una de las opciones validas.
    opciones_validas: lista de textos, por ejemplo ["1", "2", "3"].
    """
    while True:  # Se repite hasta que la respuesta sea correcta.
        respuesta = input(mensaje).strip()  # strip() quita espacios sobrantes.
        if respuesta in opciones_validas:
            return respuesta
        print("Opción no válida. Escribe una de estas: " + ", ".join(opciones_validas))


def pedir_semilla():
    """
    Pide una semilla numerica para los dados. Con Enter se genera una
    aleatoria. En ambos casos se IMPRIME para poder repetir la partida.
    """
    while True:
        texto = input("Semilla para los dados (número, o Enter para aleatoria): ").strip()
        if texto == "":
            semilla = generar_semilla_aleatoria()
            break
        try:
            semilla = int(texto)  # Si no es un entero, int() lanza ValueError.
            break
        except ValueError:
            print("Eso no es un número entero. Intenta de nuevo.")
    print("Semilla usada: " + str(semilla) + "  (úsala otra vez para repetir esta partida)")
    return semilla


def _mostrar_calculo_pnj(info):
    """Imprime la tabla de valores de las acciones del PNJ, los nodos y el tiempo."""
    print("   Valor de cada acción (visto desde el PNJ):")
    for nombre, valor in info["valores_acciones"]:
        print("     - " + nombre.ljust(22) + format(valor, "+.4f"))
    print("   Nodos recorridos : " + str(info["nodos"]))
    tiempo = info["tiempo"]
    print("   Tiempo de cálculo: " + format(tiempo, ".4f") + " s (" + format(tiempo * 1000, ".1f") + " ms)")


def jugar_partida(juego):
    """Partida completa: la persona juega los turnos impares y el PNJ Minimax los pares."""
    print("\n" + LINEA)
    print(" PARTIDA - " + juego.nombre)
    print(LINEA)

    semilla = pedir_semilla()
    rng = crear_rng(semilla)         # Generador de dados de esta partida.
    estado = juego.estado_inicial()  # Tupla con el estado de partida.

    while not juego.es_terminal(estado):
        print("\n" + LINEA_FINA)
        print(juego.formatear_estado(estado))
        acciones = juego.acciones_legales(estado)

        if juego.es_turno_pnj(estado):
            # ---------------- Turno del PNJ ----------------
            print("\n>> Turno del PNJ: calculando el árbol completo...")
            # memo=None: recorre el arbol real y cuenta los nodos exactos.
            accion, info = jugador_minimax(juego, estado, rng, None)
            _mostrar_calculo_pnj(info)
            print("   El PNJ elige: " + accion)
        else:
            # ---------------- Turno de la persona ----------------
            print("\n>> Tu turno. Acciones disponibles:")
            for numero, nombre in enumerate(acciones, start=1):  # Numeradas desde 1.
                print("   " + str(numero) + ". " + nombre)
            validas = [str(n) for n in range(1, len(acciones) + 1)]
            eleccion = int(pedir_opcion("Elige el número de tu acción: ", validas))
            accion = acciones[eleccion - 1]  # -1 porque las listas empiezan en 0.
            print("   Tú eliges: " + accion)

        # Se ejecuta la accion con el dado real y se muestra que paso.
        estado, descripcion = juego.aplicar_accion_real(estado, accion, rng)
        print("   Resultado: " + descripcion)

    # ---------------- Fin de la partida ----------------
    print("\n" + LINEA)
    print(" FIN DE LA PARTIDA")
    print(juego.formatear_estado(estado))
    resultado = juego.utilidad(estado)
    if resultado > 0:
        print(" RESULTADO: gana el PNJ (+1)")
    elif resultado < 0:
        print(" RESULTADO: ¡ganaste tú! (-1)")
    else:
        print(" RESULTADO: empate (0)")
    print(LINEA)


def menu_juego(juego):
    """Submenu de un juego: jugar una partida o correr los experimentos."""
    while True:
        print("\n" + LINEA)
        print(" " + juego.nombre)
        print(LINEA)
        print("1. Jugar una partida contra el PNJ (Minimax)")
        print("2. Correr los experimentos (punto 7.3)")
        print("3. Volver al menú principal")
        opcion = pedir_opcion("Elige (1-3): ", ["1", "2", "3"])
        if opcion == "1":
            jugar_partida(juego)
        elif opcion == "2":
            ejecutar_experimentos(juego)
        else:
            return  # Sale de esta funcion y vuelve al menu principal.


def menu_principal(juegos):
    """
    Menu inicial. `juegos` es la lista de juegos disponibles
    (la entrega main.py), asi esta capa no depende de ningun juego concreto.
    """
    while True:
        print("\n" + LINEA)
        print(" PROYECTO IA - MINIMAX CON DECISIONES ALEATORIAS")
        print(LINEA)
        for numero, juego in enumerate(juegos, start=1):
            print(str(numero) + ". " + juego.nombre)
        salir = str(len(juegos) + 1)  # La ultima opcion siempre es "Salir".
        print(salir + ". Salir")
        validas = [str(n) for n in range(1, len(juegos) + 2)]
        opcion = pedir_opcion("Elige un juego (1-" + salir + "): ", validas)
        if opcion == salir:
            print("Hasta luego.")
            return
        menu_juego(juegos[int(opcion) - 1])
