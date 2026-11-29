# Escape del laberinto

Proyecto final de **Inteligencia Artificial** (UNAM, Facultad de Ingeniería).
Juego por turnos en un tablero de 10×10: el jugador humano sale de (1, 1) e intenta llegar a la
salida en (10, 10) mientras un enemigo lo persigue. Hay 3 niveles (mapas del anexo del profesor),
cada uno con un agente distinto.

| Nivel | Escenario | Enemigo | Algoritmo |
|-------|-----------|---------|-----------|
| 1 | La granja | Mago malvado | A* (costos unitarios, heurística Manhattan) |
| 2 | La mina | Esqueleto | Minimax con poda alfa-beta |
| 3 | La playa | Tritón | Agente basado en conocimiento |

> **Estado actual:** la interfaz gráfica está terminada. Los agentes todavía son `StillAgent`
> (se quedan quietos). Falta implementar los algoritmos en `ia/`.

## Cómo ejecutar

```bash
pip install -r requirements.txt
python main.py
```

Controles: flechas o WASD para moverse, `P` pausa, `R` reinicia (siempre desde el nivel 1),
`Enter` confirma, `Esc` regresa.
Teclas de depuración: `N` gana el nivel actual, `1` / `2` / `3` saltan al nivel indicado.

## Estructura

```
tres_laberintos/
├── main.py                  # punto de entrada
├── requirements.txt
├── README.md
├── juego/                   # LÓGICA (sin Pygame)
│   ├── board.py             # Board: obstáculos, vecinos, Manhattan
│   ├── levels.py            # LevelData + los 3 mapas del PDF
│   ├── session.py           # LevelSession: turnos, victoria, captura
│   └── entities.py          # Player / Enemy (posición lógica + visual)
├── ia/                      # ALGORITMOS (equipo de IA)
│   └── agents.py            # choose_move() y registro AGENTS por nivel
└── interfaz/        # TODO lo visual (Pygame)
    ├── game.py              # bucle principal y flujo entre escenas
    ├── scenes.py            # Menú, selección de personaje, nivel, victoria/cinemática
    ├── transitions.py       # tarjetas de transición entre niveles
    ├── ui.py                # texto, paneles y botones de madera
    ├── pixelfont.py         # fuente pixelada propia
    ├── settings.py          # tamaños, colores, constantes
    ├── art.py, sprites.py   # ensamblado de arte por nivel y sprites
    ├── terrain.py           # fondos y terrenos (granja, mina, playa, agua)
    ├── props.py             # árboles, rocas, barco, antorchas...
    ├── characters.py        # héroe/heroína, mago, esqueleto, tritón
    └── gfx.py               # utilidades de dibujo pixel art
```

### Reglas de dependencia

- `interfaz` puede importar de `juego` (y `juego` solo depende de `ia.agents`).
- `ia` **no** debe importar Pygame ni nada de `interfaz`: usa solo `Board` y tuplas `(x, y)`.
- `juego` no importa Pygame.

## Cómo agregar los algoritmos

1. Crea un archivo por algoritmo en `ia/` (por ejemplo `astar.py`, `minimax.py`, `knowledge_base.py`).
2. Cada agente es una clase que hereda de `EnemyAgent` y define:

   ```python
   def choose_move(self, board, player_pos, enemy_pos):
       """Devuelve la celda (x, y) a la que se mueve el enemigo, o None para quedarse."""
   ```
3. Regístralo en el diccionario `AGENTS` de `ia/agents.py` (`1: AStarAgent`, `2: MinimaxAgent`, ...).
4. No hace falta tocar la interfaz ni `session.py`: `LevelSession` llama a `choose_move()` en cada
   turno del enemigo y solo acepta movimientos a celdas vecinas libres.

Coordenadas: `(x, y)` entre 1 y 10, `(1, 1)` abajo a la izquierda y `(10, 10)` arriba a la derecha.
Utilidades de `Board`: `is_free(pos)`, `neighbors(pos)`, `manhattan(a, b)`, `obstacles`, `exit`.

## Equipo y reparto

_(pendiente: completar con integrantes y responsabilidades)_

## Bitácora

- Etapa 1: interfaz gráfica en Pygame (arte pixel art original, 3 niveles, selección de
  personaje, cinemática final).
- Etapa 2: implementar A*, minimax con poda α-β y agente basado en conocimiento. _(pendiente)_
