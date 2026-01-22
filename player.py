import pygame
import random
from projectiles import Projectile

class Player:
    def __init__(self, width, height, left_border, right_border, top_border, bottom_border):
        self.WIDTH = width
        self.HEIGHT = height

        self.left_border = left_border
        self.right_border = right_border
        self.top_border = top_border
        self.bottom_border = bottom_border

        self.size = 175

        self.buff_text = ""
        self.buff_text_until = 0


# --- ANIMACJE GRACZA ---
        self.idle_frames = [
            pygame.transform.scale(pygame.image.load("raccoon1.png").convert_alpha(), (self.size, self.size)),
            pygame.transform.scale(pygame.image.load("raccoon2.png").convert_alpha(), (self.size, self.size)),
        ]

        self.run_frames = [
            pygame.transform.scale(pygame.image.load("raccoon3.png").convert_alpha(), (self.size, self.size)),
            pygame.transform.scale(pygame.image.load("raccoon4.png").convert_alpha(), (self.size, self.size)),
        ]

        self.frames = self.idle_frames  # start: idle
        self.is_moving = False

        self.current_frame = 0
        self.last_update = 0
        self.animation_speed = 350

        self.x = width // 2 - self.size // 2
        self.y = height // 2 - self.size // 2

        # Bazowe staty
        self.base_move_speed = 5.0
        self.move_speed_multiplier = 1.0

        self.facing_left = False

        self.base_attack_speed = 0.8
        self.base_damage = 1.0
        self.base_projectile_speed = 12.0

        self.attack_speed_multiplier = 1.0
        self.damage_multiplier = 1.0
        self.temp_fire_rate_multiplier = 1.0

        # Multi-shot
        self.shot_number = 1
        self.pending_shots = []  # fire_time_ms, target, dmg

        # Ulepszenia poziomy
        self.upgrade_levels = {
            "Impact": 0, "Rush": 0, "Health": 0, "Critical": 0,
            "Knockback": 0, "Movement": 0
        }
        self.rush_v_unlocked = False
        self.health_v_unlocked = False

        # Crit
        self.crit_chance = 0.0
        self.crit_damage_multiplier = 2.0

        # Knockback
        self.knockback_multiplier = 1.0
        self.knockback_on_damage_multiplier = 1.0

        # Dodge
        self.dodge_chance = 0.0

        self.last_shot_time = 0

        # HP
        self.max_hp = 3.0
        self.hp = self.max_hp

        # Pocisk
        ball = pygame.image.load("ball.png").convert_alpha()
        self.projectile_img = pygame.transform.scale(ball, (40, 40))

        # i-frames
        self.invincible_until = 0
        self.dodge_text_until = 0


    def center(self):
        return self.x + self.size // 2, self.y + self.size // 2

    def rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def update(self, keys, now_ms):
        dx = dy = 0
        speed = self.base_move_speed * self.move_speed_multiplier

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= speed
            self.facing_left = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += speed
            self.facing_left = False
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += speed

        #ruch
        self.x += dx
        self.y += dy

        # czy gracz się rusza
        moving_now = (dx != 0 or dy != 0)
        # jeśli zmienił stan idle/run, resetuj animację
        if moving_now != self.is_moving:
            self.is_moving = moving_now
            self.frames = self.run_frames if self.is_moving else self.idle_frames
            self.current_frame = 0
            self.last_update = now_ms

        if self.x < self.left_border: self.x = self.left_border
        if self.x + self.size > self.right_border: self.x = self.right_border - self.size
        if self.y < self.top_border: self.y = self.top_border
        if self.y + self.size > self.bottom_border: self.y = self.bottom_border - self.size

        #animacja
        if now_ms - self.last_update > self.animation_speed:
            self.last_update = now_ms
            self.current_frame = (self.current_frame + 1) % len(self.frames)

    def draw(self, screen, ox=0, oy=0):
        frame = self.frames[self.current_frame]
        if self.facing_left:
            frame = pygame.transform.flip(frame, True, False)
        screen.blit(frame, (self.x + ox, self.y + oy))

    def effective_attack_speed_seconds(self):
        t = self.base_attack_speed * self.attack_speed_multiplier

        if self.health_v_unlocked:
            bonus = 0.10 * (self.hp / 0.5)
            t /= (1.0 + bonus)

        t /= self.temp_fire_rate_multiplier
        return max(0.05, t)

    def roll_damage_with_crit(self):
        dmg = self.base_damage * self.damage_multiplier

        if self.health_v_unlocked:
            bonus = 0.10 * (self.hp / 0.5)
            dmg *= (1.0 + bonus)

        if random.random() < self.crit_chance:
            dmg *= self.crit_damage_multiplier

        return dmg

    def try_shoot(self, now_ms, enemies):
        if not enemies:
            return

        cd_ms = self.effective_attack_speed_seconds() * 1000.0
        if now_ms - self.last_shot_time < cd_ms:
            return

        px, py = self.center()
        target = min(enemies, key=lambda e: (e.x - px) ** 2 + (e.y - py) ** 2)
        self.last_shot_time = now_ms

        base_delay = 60
        for i in range(self.shot_number):
            fire_time = now_ms + i * base_delay
            dmg = self.roll_damage_with_crit()
            self.pending_shots.append((fire_time, target, dmg))

    def spawn_pending_shots(self, now_ms):
        spawned = []
        px, py = self.center()

        ready = [s for s in self.pending_shots if s[0] <= now_ms]
        self.pending_shots = [s for s in self.pending_shots if s[0] > now_ms]

        for _, target, dmg in ready:
            spawned.append(
                Projectile(px, py, target, self.base_projectile_speed, dmg, self.projectile_img)
            )
        return spawned
    
    def is_invincible(self, now_ms):
        return now_ms < self.invincible_until

    def start_iframes(self, now_ms, duration_ms=450):
        self.invincible_until = now_ms + duration_ms

    def show_dodge_text(self, now_ms, duration_ms=700):
        self.dodge_text_until = now_ms + duration_ms

    def show_buff_text(self, now_ms, text, duration_ms=900):
        self.buff_text = text
        self.buff_text_until = now_ms + duration_ms

