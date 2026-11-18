"""Personajes. Guardan la posición LÓGICA (celdas) y, aparte, una posición
VISUAL que se desliza suavemente para animar el movimiento."""
MOVE_SPEED = 8.0                    # celdas por segundo (animación visual)


class Entity:
    def __init__(self, name, pos):
        self.name = name
        self.pos = pos                       # posición lógica (x, y), 1..10
        self.vx, self.vy = float(pos[0]), float(pos[1])   # posición visual
        self.facing = 1                      # 1 = derecha, -1 = izquierda
        self.direction = "down"              # down / up / left / right (para el sprite)

    def place(self, pos):
        """Coloca al personaje sin animación."""
        self.pos = pos
        self.vx, self.vy = float(pos[0]), float(pos[1])

    def move_to(self, pos):
        dx, dy = pos[0] - self.pos[0], pos[1] - self.pos[1]
        if dx:
            self.facing = 1 if dx > 0 else -1
            self.direction = "right" if dx > 0 else "left"
        elif dy:
            self.direction = "up" if dy > 0 else "down"
        self.pos = pos

    def is_moving(self):
        return abs(self.vx - self.pos[0]) > 0.01 or abs(self.vy - self.pos[1]) > 0.01

    def update(self, dt):
        step = MOVE_SPEED * dt
        for attr, target in (("vx", self.pos[0]), ("vy", self.pos[1])):
            cur = getattr(self, attr)
            if abs(target - cur) <= step:
                setattr(self, attr, float(target))
            else:
                setattr(self, attr, cur + step if target > cur else cur - step)


class Player(Entity):
    pass


class Enemy(Entity):
    def __init__(self, name, pos, kind):
        super().__init__(name, pos)
        self.kind = kind                     # 'mage', 'skeleton', 'merman'
        self.facing = -1
