"""Datos de los tres niveles: mapas del profesor + textos de la interfaz."""
from dataclasses import dataclass, field

from juego.board import Board


@dataclass
class LevelData:
    number: int
    theme: str                 # 'farm', 'mine' o 'beach' (decide el arte)
    title: str                 # nombre del escenario
    hero_name: str
    enemy_name: str
    enemy_kind: str            # 'mage', 'skeleton' o 'merman'
    algorithm: str             # solo informativo en la interfaz
    goal_text: str
    story: str                 # frase de la pantalla de transición
    exit_name: str
    rows: list = field(default_factory=list)
    patrol: list = field(default_factory=list)   # ruta del guardián (nivel 3)

    def make_board(self):
        return Board(self.rows)


# Mapas copiados del anexo del PDF (fila superior = y 10).
LEVELS = [
    LevelData(
        number=1, theme="farm", title="La granja",
        hero_name="Aventurero", enemy_name="Mago malvado",
        enemy_kind="mage", algorithm="A*",
        goal_text="Llega al puente sin que el mago te alcance.",
        story="Un mago malvado acecha los sembradíos...",
        exit_name="Puente",
        rows=[
            "....#..G.E",
            ".....#....",
            "..#.......",
            "......#...",
            "...#......",
            ".....##...",
            "..##......",
            "......#...",
            "...#..#...",
            "P..#......",
        ],
    ),
    LevelData(
        number=2, theme="mine", title="La mina",
        hero_name="Aventurero", enemy_name="Esqueleto",
        enemy_kind="skeleton", algorithm="Minimax con poda alfa-beta",
        goal_text="Sal de la mina antes de que el esqueleto te capture.",
        story="Las galerías oscuras esconden huesos inquietos...",
        exit_name="Boca de la mina",
        rows=[
            "......G..E",
            ".##...#...",
            "...#..#...",
            ".#.#......",
            ".#...##...",
            "...#......",
            "##.#.###..",
            "...#......",
            ".##..#..#.",
            "P....#....",
        ],
    ),
    LevelData(
        number=3, theme="beach", title="La playa",
        hero_name="Aventurero", enemy_name="Hombre pez",
        enemy_kind="merman", algorithm="Basado en conocimiento",
        goal_text="Llega al barco antes de que el hombre pez te atrape.",
        story="El guardián de la costa vigila el último trecho...",
        exit_name="Barco",
        rows=[
            "......#..E",
            "......#G..",
            "....#.....",
            "......#...",
            "...#......",
            ".....#....",
            ".##..#....",
            ".....#....",
            "..##......",
            "P.........",
        ],
        # Patrullaje cíclico del PDF (solo datos; la lógica va en la etapa 2).
        patrol=[(8, 9), (9, 9), (9, 8), (8, 8)],
    ),
]
