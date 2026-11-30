# Harvest & Haunts

Proyecto final de **Inteligencia Artificial** (UNAM, Facultad de Ingeniería): *Escape del laberinto*.

Videojuego por turnos en Python con interfaz gráfica en Pygame. El jugador controla a un aventurero
(o aventurera) que debe cruzar un tablero de 10×10 desde la entrada (1, 1) hasta la salida (10, 10)
sin ser atrapado. Hay tres niveles y en cada uno el enemigo toma decisiones con una técnica de
Inteligencia Artificial distinta.

| Nivel | Escenario | Enemigo | Técnica de IA | Archivo |
|-------|-----------|---------|---------------|---------|
| 1 | La granja | Mago malvado | Búsqueda A* (costo unitario, heurística Manhattan) | `ia/astar.py` |
| 2 | La mina | Esqueleto | Minimax con poda alfa-beta (profundidad 4) | `ia/minimax.py` |
| 3 | La playa | Hombre pez | Agente basado en conocimiento (lógica proposicional) | `ia/knowledge_base.py` |

## Requisitos

- Python 3.10 o superior (probado con 3.12 y 3.13).
- [`pygame-ce`](https://pyga.me/) 2.5.8 o superior (única dependencia externa).

> `pygame-ce` y `pygame` usan el mismo nombre de módulo. Si ya tienes instalado `pygame`,
> desinstálalo antes (`pip uninstall pygame`) para evitar conflictos.

## Instalación y ejecución

```bash
git clone https://github.com/sogaliciar/Escape-del-Laberinto.git
cd Escape-del-Laberinto

# (opcional) entorno virtual
python -m venv venv
# Windows:      venv\Scripts\activate
# Linux/macOS:  source venv/bin/activate

pip install -r requirements.txt
python main.py
```

## Cómo se juega

1. En el menú principal elige **Jugar**.
2. Escoge personaje (Aventurera o Aventurero) y confirma.
3. En cada turno te mueves una casilla (arriba, abajo, izquierda o derecha); después se mueve el
   enemigo.
4. Ganas el nivel al llegar a la salida (puente, boca de la mina o barco). Si el enemigo ocupa tu
   casilla, pierdes y el juego vuelve a empezar desde el nivel 1.
5. Al superar los tres niveles se muestra la cinemática final con el total de turnos.

### Controles

| Tecla | Acción |
|-------|--------|
| Flechas / WASD | Mover al personaje |
| `Enter` / `Espacio` | Confirmar en menús |
| `P` / `Esc` | Pausa |
| `R` | Reiniciar el juego desde el nivel 1 |
| `C` | Mostrar u ocultar coordenadas del tablero |
| `F11` | Pantalla completa |

Atajos de prueba (activos mientras `DEBUG_KEYS = True` en `interfaz/settings.py`): `N` gana el nivel
actual y `1` / `2` / `3` saltan directamente al nivel indicado.

## Reglas de cada ronda

1. El jugador se mueve una celda libre.
2. Si llega a la salida, gana; si pisa al enemigo, pierde.
3. Tras una breve espera, el agente del nivel elige su movimiento con `choose_move()`.
4. Si el enemigo ocupa la celda del jugador, el jugador pierde.

`LevelSession` solo acepta movimientos del enemigo hacia celdas vecinas libres, así que ningún agente
puede atravesar obstáculos ni saltar casillas.

Coordenadas: `(x, y)` entre 1 y 10, con `(1, 1)` abajo a la izquierda y `(10, 10)` arriba a la
derecha. Los mapas de obstáculos son los del anexo del enunciado.

## Agentes

### Nivel 1: A*

El mago recalcula en cada turno la ruta más corta desde su posición hasta la posición actual del
jugador con A* (`f(n) = g(n) + h(n)`, costo 1 por paso y distancia Manhattan como heurística
admisible y consistente) y avanza solo la primera casilla de esa ruta.

### Nivel 2: Minimax con poda alfa-beta

El esqueleto (MAX) simula sus movimientos y las respuestas del jugador (MIN) hasta 4 jugadas de
profundidad. Los estados terminales son captura (+1000) y escape del jugador (−1000), con un bono
por resolverlos en menos jugadas. Al llegar al límite de profundidad se usa la evaluación
`distancia(jugador, salida) − 2 · distancia(enemigo, jugador)`.

### Nivel 3: Agente basado en conocimiento

El hombre pez patrulla el ciclo (8, 9) → (9, 9) → (9, 8) → (8, 8). Solo percibe al jugador en sus
cuatro casillas vecinas y recuerda en qué dirección lo vio por última vez (rastro). Cada turno
construye una base de conocimiento con las reglas y las percepciones y pregunta, mediante
enumeración de tabla de verdad, para qué dirección `d` se cumple `BC ⊨ Mover_d`:

- **R1:** `Detectado ⇔ J_norte ∨ J_sur ∨ J_este ∨ J_oeste`
- **R2:** `Persiguiendo ⇔ Rastro_norte ∨ Rastro_sur ∨ Rastro_este ∨ Rastro_oeste`
- **R3:** `Mover_d ⇔ J_d ∨ (¬Detectado ∧ Persiguiendo ∧ Rastro_d) ∨ (¬Detectado ∧ ¬Persiguiendo ∧ Ruta_d)`

Cada consulta usa 12 símbolos (2¹² = 4096 modelos).

## Estructura del proyecto

```
Escape-del-Laberinto/
├── main.py                  # punto de entrada
├── requirements.txt
├── README.md
├── juego/                   # lógica del juego (sin Pygame)
│   ├── board.py             # Board: obstáculos, vecinos, distancia Manhattan
│   ├── levels.py            # LevelData y los 3 mapas
│   ├── session.py           # LevelSession: turnos, victoria y captura
│   └── entities.py          # Player / Enemy (posición lógica y visual)
├── ia/                      # algoritmos de Inteligencia Artificial
│   ├── agents.py            # registro de agentes por nivel (make_agent)
│   ├── astar.py             # nivel 1: A*
│   ├── minimax.py           # nivel 2: minimax con poda alfa-beta
│   └── knowledge_base.py    # nivel 3: agente basado en conocimiento
└── interfaz/                # todo lo visual (Pygame)
    ├── game.py              # bucle principal y flujo entre escenas
    ├── scenes.py            # menú, selección de personaje, niveles, victoria
    ├── transitions.py       # tarjetas de transición entre niveles
    ├── ui.py                # texto, paneles y botones
    ├── pixelfont.py         # fuente pixelada propia
    ├── settings.py          # tamaños, colores, teclas
    ├── art.py, sprites.py   # ensamblado del arte por nivel y sprites
    ├── terrain.py           # fondos y terrenos (granja, mina, playa)
    ├── props.py             # árboles, rocas, barco, antorchas...
    ├── characters.py        # aventurero/a, mago, esqueleto, hombre pez
    └── gfx.py               # utilidades de dibujo pixel art
```

Las capas están separadas: `ia/` solo usa `Board` y tuplas `(x, y)`, `juego/` no importa Pygame y
`interfaz/` es la única capa que dibuja. Todo el arte se genera por código al iniciar el juego; no
hay archivos de imagen externos.
