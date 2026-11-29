"""Personajes ORIGINALES en pixel art (16x24 px nativos, estilo "chibi" de juego de granja).

Héroes: dos aventureros (mujer y hombre) con 3 vistas (frente, espalda, lado) y
4 cuadros de caminata. Enemigos: mago, esqueleto y hombre pez.
"""
import pygame

from interfaz.gfx import surf, outline, shade, from_pattern, lit_blob, ramp, poly

W, H = 16, 24


def R(s, color, x, y, w=1, h=1):
    s.fill(color, (x, y, w, h))


# ----------------------------------------------------------------------
# Estilos de los aventureros
# ----------------------------------------------------------------------
SKIN = (250, 208, 170)
SKIN_D = (222, 168, 132)
BLUSH = (246, 150, 150)
EYE = (52, 38, 70)

STYLES = {
    "f": dict(
        hair=(112, 66, 44), hair_l=(160, 100, 64), hair_d=(76, 44, 34),
        hat=(238, 202, 112), hat_l=(255, 232, 156), hat_d=(190, 140, 70), band=(70, 150, 86),
        leaf=(112, 204, 108),
        shirt=(248, 240, 216), shirt_d=(214, 198, 170),
        bottom=(70, 120, 172), bottom_d=(52, 88, 138), trim=(255, 210, 90),
        boots=(122, 78, 50), boots_d=(84, 52, 38), long_hair=True),
    "m": dict(
        hair=(62, 44, 40), hair_l=(104, 74, 58), hair_d=(40, 28, 30),
        hat=(86, 156, 100), hat_l=(128, 200, 132), hat_d=(52, 106, 70), band=(236, 196, 90),
        leaf=(236, 196, 90),
        shirt=(226, 96, 80), shirt_d=(172, 62, 58),
        bottom=(98, 112, 168), bottom_d=(68, 78, 128), trim=(255, 210, 90),
        boots=(122, 78, 50), boots_d=(84, 52, 38), long_hair=False),
}


def _legs_front(s, P, frame):
    lift = {1: (1, 0), 3: (0, 1)}.get(frame, (0, 0))      # (izq, der) pierna levantada
    for i, x in enumerate((5, 8)):
        y = 19 - lift[i]
        R(s, P["bottom"], x, y, 3, 2)
        R(s, P["bottom_d"], x + 2, y, 1, 2)
        R(s, P["boots"], x, y + 2, 3, 2)
        R(s, P["boots_d"], x, y + 3, 3, 1)


def _legs_side(s, P, frame):
    if frame in (0, 2):
        offs = ((6, 19), (7, 19))
    elif frame == 1:
        offs = ((4, 19), (9, 18))
    else:
        offs = ((9, 19), (4, 18))
    for k, (x, y) in enumerate(offs):
        R(s, P["bottom_d"] if k == 0 else P["bottom"], x, y, 3, 2)
        R(s, P["boots"], x, y + 2, 4 if k == 1 else 3, 2)
        R(s, P["boots_d"], x, y + 3, 4 if k == 1 else 3, 1)


def _torso_front(s, P, frame, back=False):
    swing = {1: (1, -1), 3: (-1, 1)}.get(frame, (0, 0))
    # brazos
    for i, x in enumerate((2, 12)):
        y = 14 + swing[i]
        R(s, P["shirt"] if i else P["shirt_d"], x, y, 2, 3)
        R(s, SKIN, x, y + 3, 2, 2)
    # torso
    R(s, P["shirt"], 4, 13, 8, 6)
    R(s, P["shirt_d"], 10, 13, 2, 6)
    R(s, P["shirt_d"], 4, 13, 8, 1)
    # parte de abajo (peto/falda o pantalón)
    R(s, P["bottom"], 4, 16, 8, 3)
    R(s, P["bottom_d"], 10, 16, 2, 3)
    R(s, P["bottom_d"], 4, 18, 8, 1)
    if not back:
        R(s, P["bottom"], 6, 14, 1, 2)
        R(s, P["bottom"], 9, 14, 1, 2)
        R(s, P["trim"], 6, 16, 1, 1)
        R(s, P["trim"], 9, 16, 1, 1)
    else:
        R(s, P["bottom_d"], 6, 14, 1, 2)
        R(s, P["bottom_d"], 9, 14, 1, 2)


def _hat_front(s, P, kind):
    if kind == "f":                       # sombrero de paja de ala ancha con hoja
        R(s, P["hat"], 5, 1, 6, 4)
        R(s, P["hat_l"], 5, 1, 2, 3)
        R(s, P["hat_d"], 10, 2, 1, 3)
        R(s, P["band"], 5, 4, 6, 1)
        for x in range(1, 15):
            y = 5 if 3 <= x <= 12 else 6
            R(s, P["hat"], x, y - 1, 1, 2)
        R(s, P["hat_l"], 2, 4, 5, 1)
        R(s, P["hat_d"], 1, 6, 14, 1)
        R(s, P["hat_d"], 9, 5, 5, 1)
        R(s, P["leaf"], 11, 0, 2, 1)
        R(s, P["leaf"], 12, 1, 1, 1)
        R(s, shade(P["leaf"], 0.7), 11, 1, 1, 1)
    else:                                 # gorra verde de explorador
        R(s, P["hat"], 4, 2, 8, 4)
        R(s, P["hat"], 5, 1, 6, 1)
        R(s, P["hat_l"], 5, 2, 3, 2)
        R(s, P["hat_d"], 10, 3, 2, 3)
        R(s, P["band"], 4, 5, 8, 1)
        R(s, P["hat_d"], 3, 6, 10, 1)
        R(s, P["hat"], 4, 6, 8, 1)
        R(s, P["hat_d"], 4, 7, 8, 1)
        R(s, P["leaf"], 7, 3, 2, 1)


def _head_front(s, P, kind):
    # cabello largo por detrás
    if P["long_hair"]:
        R(s, P["hair_d"], 3, 6, 10, 10)
    R(s, SKIN, 4, 6, 8, 7)
    R(s, SKIN, 5, 13, 6, 1)
    R(s, SKIN_D, 4, 12, 1, 1)
    R(s, SKIN_D, 11, 12, 1, 1)
    # ojos y mejillas
    R(s, EYE, 6, 9, 1, 2)
    R(s, EYE, 9, 9, 1, 2)
    R(s, (255, 255, 255), 6, 9, 1, 1)
    R(s, (255, 255, 255), 9, 9, 1, 1)
    R(s, BLUSH, 5, 11, 1, 1)
    R(s, BLUSH, 10, 11, 1, 1)
    R(s, SKIN_D, 7, 12, 2, 1)
    # cabello: flequillo y patillas
    R(s, P["hair"], 4, 6, 8, 2)
    R(s, P["hair_l"], 5, 6, 3, 1)
    R(s, P["hair"], 4, 8, 1, 3)
    R(s, P["hair"], 11, 8, 1, 3)
    R(s, SKIN, 7, 7, 2, 1)
    if P["long_hair"]:
        R(s, P["hair"], 3, 8, 1, 8)
        R(s, P["hair"], 12, 8, 1, 8)
        R(s, P["hair_d"], 12, 10, 1, 6)
    _hat_front(s, P, kind)


def _head_back(s, P, kind):
    R(s, P["hair"], 4, 5, 8, 8)
    R(s, P["hair_l"], 5, 6, 3, 2)
    R(s, P["hair_d"], 4, 11, 8, 2)
    if P["long_hair"]:
        R(s, P["hair"], 3, 7, 10, 10)
        R(s, P["hair_d"], 3, 14, 10, 3)
        R(s, P["hair_l"], 5, 9, 2, 4)
    else:
        R(s, SKIN_D, 5, 13, 6, 1)
    _hat_front(s, P, kind)
    # sin cara: tapa el frente del ala
    if kind == "m":
        R(s, P["hat_d"], 3, 6, 10, 1)


def _head_side(s, P, kind):
    # cabello largo por detrás
    if P["long_hair"]:
        R(s, P["hair_d"], 3, 7, 4, 10)
        R(s, P["hair"], 3, 7, 3, 9)
    R(s, SKIN, 5, 6, 7, 7)
    R(s, SKIN, 12, 9, 1, 2)                      # nariz
    R(s, SKIN_D, 5, 12, 2, 1)
    R(s, EYE, 9, 9, 1, 2)
    R(s, (255, 255, 255), 9, 9, 1, 1)
    R(s, BLUSH, 8, 11, 1, 1)
    R(s, P["hair"], 4, 6, 4, 6)
    R(s, P["hair_l"], 5, 6, 2, 2)
    R(s, P["hair"], 8, 6, 3, 2)
    if kind == "f":                               # sombrero visto de lado
        R(s, P["hat"], 5, 1, 6, 4)
        R(s, P["hat_l"], 5, 1, 2, 3)
        R(s, P["hat_d"], 10, 2, 1, 3)
        R(s, P["band"], 5, 4, 6, 1)
        R(s, P["hat"], 2, 4, 13, 2)
        R(s, P["hat_l"], 3, 4, 6, 1)
        R(s, P["hat_d"], 2, 6, 13, 1)
        R(s, P["leaf"], 5, 0, 2, 1)
        R(s, P["leaf"], 4, 1, 1, 1)
    else:
        R(s, P["hat"], 4, 2, 7, 4)
        R(s, P["hat"], 5, 1, 5, 1)
        R(s, P["hat_l"], 5, 2, 3, 2)
        R(s, P["hat_d"], 4, 4, 2, 2)
        R(s, P["band"], 4, 5, 7, 1)
        R(s, P["hat_d"], 10, 5, 5, 2)                # visera
        R(s, P["hat"], 10, 5, 5, 1)


def _torso_side(s, P, frame):
    swing = {1: -2, 3: 2}.get(frame, 0)
    R(s, P["shirt"], 5, 13, 6, 6)
    R(s, P["shirt_d"], 5, 13, 2, 6)
    R(s, P["bottom"], 5, 16, 6, 3)
    R(s, P["bottom_d"], 5, 16, 2, 3)
    R(s, P["bottom_d"], 5, 18, 6, 1)
    R(s, P["trim"], 9, 16, 1, 1)
    # brazo cercano
    ax = 6 + swing
    R(s, P["shirt_d"], ax, 14, 3, 3)
    R(s, SKIN, ax, 17, 3, 2)
    R(s, SKIN_D, ax, 18, 3, 1)


def make_hero_frame(style, direction, frame):
    P = STYLES[style]
    s = surf(W, H)
    if direction == "right" or direction == "left":
        _legs_side(s, P, frame)
        _torso_side(s, P, frame)
        _head_side(s, P, style)
        if P["long_hair"]:
            R(s, P["hair"], 3, 11, 3, 6)
            R(s, P["hair_d"], 3, 15, 3, 2)
    elif direction == "up":
        _legs_front(s, P, frame)
        _torso_front(s, P, frame, back=True)
        _head_back(s, P, style)
    else:
        _legs_front(s, P, frame)
        _torso_front(s, P, frame)
        _head_front(s, P, style)
        if P["long_hair"]:                         # mechones al frente
            R(s, P["hair"], 4, 12, 2, 4)
            R(s, P["hair"], 10, 12, 2, 4)
            R(s, P["hair_d"], 11, 13, 1, 3)
    out = outline(s)
    if direction == "left":
        out = pygame.transform.flip(out, True, False)
    return out


# ----------------------------------------------------------------------
# Enemigos (16x24, 1 px de margen para el contorno)
# ----------------------------------------------------------------------
def make_mage():
    s = surf(W, H)
    robe, robe_l, robe_d = (122, 66, 182), (166, 112, 222), (74, 38, 122)
    # bastón con orbe
    R(s, (128, 86, 50), 13, 8, 1, 14)
    R(s, (96, 62, 38), 13, 14, 1, 8)
    lit_blob(s, 13.5, 6.5, 2.2, 2.2, [(40, 160, 140), (70, 220, 190), (150, 255, 230), (230, 255, 250)])
    # túnica
    poly(s, robe, [(4, 12), (11, 12), (13, 22), (2, 22)])
    poly(s, robe_l, [(4, 12), (6, 12), (5, 22), (2, 22)])
    poly(s, robe_d, [(10, 12), (11, 12), (13, 22), (10, 22)])
    for x in (6, 8):
        R(s, robe_d, x, 16, 1, 6)
    R(s, (255, 205, 90), 4, 15, 8, 1)            # cinturón
    R(s, (255, 236, 150), 7, 15, 2, 1)
    # manos
    R(s, (200, 218, 170), 12, 12, 2, 2)
    R(s, robe, 3, 12, 3, 3)
    # cara y barba
    R(s, (200, 218, 170), 5, 7, 6, 5)
    R(s, (255, 70, 70), 6, 9, 1, 1)
    R(s, (255, 70, 70), 9, 9, 1, 1)
    R(s, (255, 190, 190), 6, 8, 1, 1)
    R(s, (255, 190, 190), 9, 8, 1, 1)
    R(s, (236, 236, 246), 5, 11, 6, 3)
    R(s, (200, 200, 220), 6, 14, 4, 1)
    R(s, (200, 200, 220), 7, 15, 2, 1)
    R(s, (150, 150, 180), 5, 13, 1, 1)
    # sombrero puntiagudo con estrella
    poly(s, robe, [(3, 8), (13, 8), (10, 6), (9, 3), (7, 1), (6, 3), (5, 6)])
    poly(s, robe_l, [(3, 8), (6, 6), (7, 1), (6, 3), (5, 6)])
    R(s, robe_d, 3, 7, 10, 1)
    R(s, (255, 205, 90), 4, 7, 8, 1)
    R(s, (255, 236, 150), 8, 4, 1, 2)
    R(s, (255, 236, 150), 7, 5, 3, 1)
    R(s, robe_d, 5, 8, 6, 1)
    return outline(s)


def make_skeleton():
    s = surf(W, H)
    bone, bone_l, bone_d = (236, 230, 214), (255, 252, 240), (170, 160, 146)
    void = (38, 26, 44)
    # piernas
    for x in (5, 9):
        R(s, bone, x, 18, 2, 4)
        R(s, bone_d, x + 1, 18, 1, 4)
        R(s, bone_l, x - 1, 22, 4, 1)
        R(s, bone, x - 1, 21, 4, 1)
    # costillas y columna
    R(s, void, 5, 12, 6, 6)
    R(s, bone, 7, 11, 2, 8)
    for y in (12, 14, 16):
        R(s, bone, 4, y, 8, 1)
        R(s, bone_d, 10, y, 2, 1)
    R(s, bone, 5, 18, 6, 1)
    R(s, bone_l, 4, 12, 2, 1)
    # trapo roto y cinturón
    R(s, (150, 90, 70), 4, 18, 8, 2)
    R(s, (110, 62, 50), 4, 19, 3, 1)
    R(s, (110, 62, 50), 9, 19, 3, 1)
    # brazos
    R(s, bone, 2, 12, 2, 6)
    R(s, bone, 12, 12, 2, 6)
    R(s, bone_d, 13, 12, 1, 6)
    R(s, bone_l, 2, 17, 2, 1)
    # pico de minero
    R(s, (128, 86, 50), 14, 8, 1, 11)
    R(s, (150, 152, 170), 12, 7, 3, 1)
    R(s, (180, 182, 200), 11, 8, 1, 1)
    R(s, (150, 152, 170), 15 - 1, 8, 1, 1)
    # cráneo
    lit_blob(s, 8, 6.5, 5.2, 4.6, [bone_d, (205, 198, 184), bone, bone_l])
    R(s, bone, 5, 9, 6, 3)
    R(s, bone_d, 10, 9, 1, 3)
    R(s, void, 5, 5, 2, 3)
    R(s, void, 9, 5, 2, 3)
    R(s, (255, 70, 70), 6, 6, 1, 1)
    R(s, (255, 70, 70), 10, 6, 1, 1)
    R(s, void, 7, 8, 2, 1)
    for x in (5, 7, 9):
        R(s, void, x, 11, 1, 1)
    # casco de minero con linterna
    R(s, (236, 176, 56), 4, 1, 8, 3)
    R(s, (255, 214, 100), 5, 1, 3, 1)
    R(s, (190, 130, 40), 4, 3, 8, 1)
    R(s, (255, 250, 200), 7, 2, 2, 1)
    return outline(s)


def make_merman():
    s = surf(W, H)
    skin, skin_l, skin_d = (62, 170, 160), (110, 214, 196), (36, 112, 118)
    fin, fin_l = (255, 150, 72), (255, 204, 120)
    # cola de pez abajo
    poly(s, skin, [(4, 18), (11, 18), (12, 20), (8, 22), (4, 20)])
    poly(s, fin, [(3, 20), (1, 23), (5, 22)])
    poly(s, fin, [(12, 20), (14, 23), (10, 22)])
    R(s, fin_l, 2, 22, 2, 1)
    R(s, skin_d, 9, 18, 2, 3)
    # torso con escamas
    R(s, skin, 4, 12, 8, 6)
    R(s, skin_l, 4, 12, 3, 5)
    R(s, skin_d, 10, 12, 2, 6)
    for x, y in ((6, 14), (8, 14), (7, 16), (9, 16), (5, 16)):
        R(s, skin_d, x, y, 1, 1)
    R(s, (236, 230, 200), 6, 12, 4, 6)            # panza
    R(s, (200, 196, 168), 9, 12, 1, 6)
    # aletas en brazos y tridente
    R(s, skin, 2, 12, 2, 5)
    R(s, skin, 12, 12, 2, 5)
    R(s, fin, 1, 13, 1, 3)
    R(s, (200, 204, 216), 14, 3, 1, 19)
    R(s, (160, 164, 180), 14, 12, 1, 10)
    for x in (13, 15):
        R(s, (225, 230, 240), x, 1, 1, 3)
    R(s, (225, 230, 240), 14, 0, 1, 2)
    R(s, (225, 230, 240), 13, 3, 3, 1)
    # cabeza
    lit_blob(s, 8, 8, 5, 4.6, [skin_d, skin, skin_l, (150, 236, 214)])
    R(s, fin, 6, 1, 4, 2)                        # cresta
    R(s, fin_l, 7, 0, 2, 1)
    R(s, fin, 4, 3, 1, 3)
    R(s, fin, 11, 3, 1, 3)
    R(s, (255, 230, 90), 5, 7, 2, 2)             # ojos
    R(s, (255, 230, 90), 10, 7, 2, 2)
    R(s, (30, 30, 40), 6, 8, 1, 1)
    R(s, (30, 30, 40), 10, 8, 1, 1)
    R(s, (216, 96, 110), 6, 11, 4, 1)            # boca con colmillos
    R(s, (255, 255, 255), 6, 12, 1, 1)
    R(s, (255, 255, 255), 9, 12, 1, 1)
    # branquias
    R(s, skin_d, 3, 9, 1, 2)
    R(s, skin_d, 12, 9, 1, 2)
    return outline(s)


HERO_DIRS = ("down", "up", "left", "right")


def make_all_heroes():
    """{(estilo, dirección, cuadro): Surface}"""
    out = {}
    for style in STYLES:
        for d in HERO_DIRS:
            for f in range(4):
                out[(style, d, f)] = make_hero_frame(style, d, f)
    return out
