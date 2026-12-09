import random

# Generador independiente para que la partida se pueda repetir.
def crear_rng(semilla=None):
    return random.Random(semilla)


def generar_semilla_aleatoria():
    return random.SystemRandom().randrange(1000000)


# Lanzamientos reales de los dados.
def lanzar_d4(rng):
    return rng.randint(1, 4)


def lanzar_d6(rng):
    return rng.randint(1, 6)


# Probabilidades para los nodos de azar (cara, probabilidad).
PROB_D4 = [(cara, 1 / 4) for cara in range(1, 5)]


def prob_d6_al_menos(k):
    # Probabilidad de sacar k o mas y probabilidad de fallar.
    return (7 - k) / 6, (k - 1) / 6
