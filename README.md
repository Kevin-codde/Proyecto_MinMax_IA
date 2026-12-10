# Proyecto: juego de rol con minimax y decisiones aleatorias

Inteligencia Artificial, Universidad del Valle.
Una persona juega contra un PNJ que decide con **minimax con nodos de azar** (expectiminimax),
buscando siempre hasta el final de la partida (6 turnos), sin función de evaluación.

Escenarios implementados (los dos que escogió el equipo):

| Opción | Escenario | Persona | PNJ |
|---|---|---|---|
| 1 | La cripta del nigromante | Paladín | Nigromante |
| 3 | La guarida del dragón | Pícaro | Guardián |

## Estructura (y responsables)
## Integrantes

* **Kevin Andres Bejarano** — Código: `2067678`
* **Jose David Marmol Otero** — Código: `2266370`
* **Luis David Mendoza Manzano** — Código: `2067621`




### Jugar una partida
`python main.py` → opción 1 → escenario → semilla. Cada turno muestra el estado, las acciones
legales (numeradas) y el resultado del dado. En el turno del PNJ muestra el **valor de cada acción**,
la elegida, los **nodos recorridos** y el **tiempo**.

**Semilla:** si se pulsa Enter se genera una al azar y se muestra. Escribiendo esa misma semilla
(y tomando las mismas decisiones) se repite exactamente la misma partida.

### Experimentos
`python main.py` → opción 2. Los resultados se muestran y se **agregan** a
`resultados_experimentos.txt` (borren ese archivo antes de repetir, para no duplicar).
Con la misma `SEMILLA_BASE` (2026, en `Experimentos/experimentos.py`) los resultados son idénticos
en cada ejecución.

## Estructura de carpetas

```
Proyecto_Minimax/
├── main.py                   menú principal (jugar / experimentos)
├── README.md
├── Juego/                    SOLO reglas (sin IA, sin print, sin input)
│   ├── dados.py              probabilidades exactas (Fraction) y dados con semilla
│   ├── opcion_a.py    reglas de la cripta del nigromante
│   └── opcion_c.py    reglas de la guarida del dragón
├── IA/                       SOLO decisión
│   ├── minimax.py            nodos MAX, MIN y AZAR; cuenta nodos y tiempo
│   |
│   └── jugadores.py          jugadores minimax, voraz y azar
├── UI/
│   └── consola.py            menús y mensajes por consola
└── Experimentos/
    ├── experimentos.py       los 3 experimentos del punto 7.3
     
```



**Opción 1 (cripta):**
1. El escudo solo se gasta cuando recibe daño. Si el ataque falla no se gasta; si el escudo reduce el daño a 0, sí se gasta.
2. «Drenar vida» cura tanto como el daño efectivo (después del escudo).
3. La Poción es legal aunque el paladín tenga la vida llena.
4. Toda curación se limita a los PV iniciales.

**Opción 3 (dragón):**
1. «Esconderse» es legal aunque el pícaro ya esté escondido.
2. Los personajes pueden entrar a la sala del otro.
3. Al caminar o correr, el pícaro deja de estar escondido.
4. Al correr solo se recoge el tesoro de la sala de llegada.
5. Si el ruido llega a 3 en el último turno, gana el guardián.

**Jugador voraz** (decisión de diseño nuestra): mira solo el valor esperado inmediato de cada acción.
Cripta: diferencia de vida (propia − rival). Dragón: 10 puntos por tesoro y −5 por ruido, desde el
punto de vista del pícaro.

