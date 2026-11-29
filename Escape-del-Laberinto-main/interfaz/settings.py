"""Constantes globales del juego (tamaños, colores de tema, teclas)."""
import pygame

# --- Ventana -----------------------------------------------------------
# El arte se dibuja en "píxeles nativos" y se escala SCALE veces
# (sin suavizado) para conservar el aspecto pixel art.
SCALE = 3
NATIVE_TILE = 16
TILE = NATIVE_TILE * SCALE          # 48 px por celda en pantalla
WIDTH, HEIGHT = 960, 678            # 320x226 píxeles nativos
FPS = 60

# --- Tablero -----------------------------------------------------------
GRID = 10                           # tablero de 10 x 10
FRAME = 24                          # grosor del marco decorativo (px)
BOARD_X, BOARD_Y = 24, 48           # esquina superior izquierda del marco
INNER_X, INNER_Y = BOARD_X + FRAME, BOARD_Y + FRAME   # esquina de la celda (1,10)
BOARD_PX = GRID * TILE              # 480
FRAME_PX = BOARD_PX + 2 * FRAME     # 528

PANEL_RECT = pygame.Rect(576, 48, 360, 528)
MESSAGE_RECT = pygame.Rect(124, 592, 428, 72)

# --- Movimiento --------------------------------------------------------
# Coordenadas 1..10 con (1,1) abajo-izquierda y (10,10) arriba-derecha.
# Por eso "arriba" suma 1 a y.
UP, DOWN, LEFT, RIGHT = (0, 1), (0, -1), (-1, 0), (1, 0)

KEY_TO_DIR = {
    pygame.K_UP: UP, pygame.K_w: UP,
    pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT, pygame.K_a: LEFT,
    pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT,
}

from juego.entities import MOVE_SPEED   # celdas por segundo (animación)

# Teclas de prueba para el equipo: N = ganar el nivel, 1/2/3 = saltar a un nivel.
DEBUG_KEYS = True

# --- Colores base de la interfaz --------------------------------------
INK = (44, 28, 24)
CREAM = (255, 244, 214)
GOLD = (255, 205, 90)
RED = (226, 76, 70)
BLUE = (96, 176, 255)

# --- Aventureros jugables ---------------------------------------------
HEROES = {"f": "Aventurera", "m": "Aventurero"}
