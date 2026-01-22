import pygame
import math

class Projectile:
    def __init__(self, x, y, target, speed, damage, img):
        self.size = img.get_width()
        self.damage = damage
        self.x = x
        self.y = y
        self.img = img

        dx = (target.x + target.size / 2) - x
        dy = (target.y + target.size / 2) - y
        dist = math.hypot(dx, dy) or 1.0

        self.vx = dx / dist * speed
        self.vy = dy / dist * speed

    def update(self):
        self.x += self.vx
        self.y += self.vy

    def draw(self, screen, ox=0, oy=0):
        screen.blit(self.img, (self.x + ox, self.y + oy))

