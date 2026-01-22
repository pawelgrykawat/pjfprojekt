import pygame
import random
import math

class BaseEnemy:
    def __init__(self, size, speed, hp, img_paths, scale_factor, width, height):
        self.size = int(size * scale_factor)
        self.speed = speed
        self.hp = hp

        # ---- animacja ----
        if isinstance(img_paths, (list, tuple)):
            raw_frames = [pygame.image.load(p).convert_alpha() for p in img_paths]
            self.frames_left = [pygame.transform.scale(img, (self.size, self.size)) for img in raw_frames]
        else:
            img = pygame.image.load(img_paths).convert_alpha()
            self.frames_left = [pygame.transform.scale(img, (self.size, self.size))]

        self.frames_right = [pygame.transform.flip(f, True, False) for f in self.frames_left]

        self.anim_index = 0
        self.anim_timer = 0
        self.anim_interval = 500
        # default
        self.facing_left = True

        # ---- knockback ----
        self.kb_vx = 0.0
        self.kb_vy = 0.0
        self.kb_damping = 0.85

        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            self.x = random.randint(0, width)
            self.y = -self.size
        elif side == "bottom":
            self.x = random.randint(0, width)
            self.y = height + self.size
        elif side == "left":
            self.x = -self.size
            self.y = random.randint(0, height)
        else:
            self.x = width + self.size
            self.y = random.randint(0, height)

    def center(self):
        return self.x + self.size / 2, self.y + self.size / 2

    def add_knockback_from_point(self, px, py, strength):
        ex, ey = self.center()
        dx = ex - px
        dy = ey - py
        dist = math.hypot(dx, dy) or 1.0
        dx /= dist
        dy /= dist
        self.kb_vx += dx * strength
        self.kb_vy += dy * strength

    def update(self, px, py, dt_ms):
        # kierunek do gracza
        dx = px - self.x
        dy = py - self.y

        self.facing_left = (dx < 0)

        dist = math.hypot(dx, dy) or 1.0
        dx /= dist
        dy /= dist

        # ruch AI
        self.x += dx * self.speed
        self.y += dy * self.speed

        # knockback
        self.x += self.kb_vx
        self.y += self.kb_vy
        self.kb_vx *= self.kb_damping
        self.kb_vy *= self.kb_damping
        if abs(self.kb_vx) < 0.01: self.kb_vx = 0.0
        if abs(self.kb_vy) < 0.01: self.kb_vy = 0.0

        # animacja
        if len(self.frames_left) > 1:
            self.anim_timer += dt_ms
            if self.anim_timer >= self.anim_interval:
                self.anim_timer = 0
                self.anim_index = (self.anim_index + 1) % len(self.frames_left)

    def current_frame(self):
        if self.facing_left:
            return self.frames_left[self.anim_index]
        return self.frames_right[self.anim_index]

    def hit(self, dmg):
        self.hp -= dmg
        return self.hp <= 0

    def draw(self, screen, ox=0, oy=0):
        screen.blit(self.current_frame(), (self.x + ox, self.y + oy))

    def rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

class EnemyBasic(BaseEnemy):
    def __init__(self, width, height, scale_factor=3):
        super().__init__(
            size=60,
            speed=2.0,
            hp=1,
            img_paths=["apple1.png", "apple2.png"],
            scale_factor=scale_factor,
            width=width,
            height=height
        )
        self.anim_interval = 300

class EnemyFastTank(BaseEnemy):
    def __init__(self, width, height, scale_factor=3):
        super().__init__(
            size=75,
            speed=2.5,
            hp=3,
            img_paths="fish.png",
            scale_factor=scale_factor,
            width=width,
            height=height
        )
        self.sprite_w = int(self.size*1.1) #szerokosc i wysokosc
        self.sprite_h = int(self.size*0.7)

        self.frames_left = [
            pygame.transform.smoothscale(img, (self.sprite_w, self.sprite_h))
            for img in self.frames_left
        ]
        self.frames_right = [
            pygame.transform.flip(f, True, False)
            for f in self.frames_left
        ]

class EnemyTank(BaseEnemy):
    def __init__(self, width, height, scale_factor=3):
        # animacja
        super().__init__(size=100, speed=1.2, hp=6, img_paths=["donut1.png", "donut2.png"],
                         scale_factor=scale_factor, width=width, height=height)
