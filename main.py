import pygame
import sys
import math
import random

from player import Player
from waves import build_wave_queue
from upgrades import get_upgrade_choices, apply_upgrade, roll_rush_v_buff
from ui import draw_upgrade_selection

pygame.init()

WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Raccoon Game")

clock = pygame.time.Clock()

FONT_PATH = "font.ttf"

font = pygame.font.Font(FONT_PATH, 80)
title_font = pygame.font.Font(FONT_PATH, 140)
big_font = pygame.font.Font(FONT_PATH, 150)

# pauza font
pause_font = pygame.font.Font(FONT_PATH, 160)
pause_hint_font = pygame.font.Font(FONT_PATH, 60)

background = pygame.image.load("background.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

left_border = 480
right_border = WIDTH - 500
top_border = 260
bottom_border = HEIGHT - 440

# --- HEARTS UI ---
full_heart = pygame.image.load("full.png").convert_alpha()
half_heart = pygame.image.load("half.png").convert_alpha()
empty_heart = pygame.image.load("empty.png").convert_alpha()

HEART_W = 100
HEART_H = 80

full_heart = pygame.transform.smoothscale(full_heart, (HEART_W, HEART_H))
half_heart = pygame.transform.smoothscale(half_heart, (HEART_W, HEART_H))
empty_heart = pygame.transform.smoothscale(empty_heart, (HEART_W, HEART_H))


def reset_game():
    player = Player(WIDTH, HEIGHT, left_border, right_border, top_border, bottom_border)
    wave = 1
    enemies = []
    projectiles = []
    wave_queue = build_wave_queue(wave)
    enemy_spawn_timer = 0
    enemy_spawn_interval = 600
    game_over = False
    choosing_upgrade = False
    upgrade_choices = []
    rerolls_left = 1
    return player, wave, enemies, projectiles, wave_queue, enemy_spawn_timer, enemy_spawn_interval, game_over, choosing_upgrade, upgrade_choices, rerolls_left


def push_all_enemies_back(player, enemies, base_strength=6.0):
    #odrzut przeciwnikow po otrzymaniu obrażeń /dodge
    px, py = player.center()
    strength = base_strength * player.knockback_on_damage_multiplier
    for e in enemies:
        e.add_knockback_from_point(px, py, strength)


def get_shake_offset(now_ms, shake_until_ms, strength):
    if now_ms >= shake_until_ms:
        return 0, 0
    return random.randint(-strength, strength), random.randint(-strength, strength)


def draw_hearts(screen, x, y, hp, max_hp, full_img, half_img, empty_img, gap=6):
    cur_halves = int(round(hp * 2))
    max_halves = int(round(max_hp * 2))
    hearts = max_halves // 2

    for i in range(hearts):
        draw_x = x + i * (full_img.get_width() + gap)
        draw_y = y
        filled = cur_halves - (i * 2)

        if filled >= 2:
            screen.blit(full_img, (draw_x, draw_y))
        elif filled == 1:
            screen.blit(half_img, (draw_x, draw_y))
        else:
            screen.blit(empty_img, (draw_x, draw_y))


player, wave, enemies, projectiles, wave_queue, enemy_spawn_timer, enemy_spawn_interval, game_over, choosing_upgrade, upgrade_choices, rerolls_left = reset_game()

restart_rect = pygame.Rect(0, 0, 360, 110)
restart_rect.center = (WIDTH // 2, HEIGHT // 2 + 40)

#flash + shake ---
flash_until = 0
shake_until = 0
shake_strength = 10

# --- PAUSE ---
paused = False

running = True
while running:
    dt = clock.tick(60)
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # ESC - pauza
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if (not choosing_upgrade) and (not game_over):
                paused = not paused

        # GAME OVER: restart
        if game_over and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = pygame.mouse.get_pos()
            if restart_rect.collidepoint(mx, my):
                player, wave, enemies, projectiles, wave_queue, enemy_spawn_timer, enemy_spawn_interval, game_over, choosing_upgrade, upgrade_choices, rerolls_left = reset_game()
                paused = False
                flash_until = 0
                shake_until = 0

        # UPGRADE
        if choosing_upgrade and (not paused) and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = pygame.mouse.get_pos()

            # klik w kartę
            for i, r in enumerate(upgrade_rects):
                if r.collidepoint(mx, my):
                    apply_upgrade(player, upgrade_choices[i])
                    choosing_upgrade = False

                    roll_rush_v_buff(player, now)

                    wave_queue = build_wave_queue(wave)
                    enemies.clear()
                    projectiles.clear()
                    enemy_spawn_timer = 0
                    enemy_spawn_interval = 600
                    break

            # klik w reroll
            if choosing_upgrade and reroll_rect.collidepoint(mx, my) and rerolls_left > 0:
                rerolls_left -= 1
                upgrade_choices = get_upgrade_choices(player, k=3)

                if not upgrade_choices:
                    choosing_upgrade = False
                    roll_rush_v_buff(player, now)
                    wave_queue = build_wave_queue(wave)
                    enemies.clear()
                    projectiles.clear()
                    enemy_spawn_timer = 0
                    enemy_spawn_interval = 600

    # UPDATE
    if (not game_over) and (not choosing_upgrade) and (not paused):
        keys = pygame.key.get_pressed()
        player.update(keys, now)
        px, py = player.center()

        # spawn wrogów z kolejki
        enemy_spawn_timer += dt
        if wave_queue and enemy_spawn_timer > enemy_spawn_interval:
            enemy_spawn_timer = 0
            enemy_cls = wave_queue.pop(0)
            enemies.append(enemy_cls(WIDTH, HEIGHT))
            enemy_spawn_interval = max(200, 600 - wave * 10)

        # strzelanie
        player.try_shoot(now, enemies)
        projectiles.extend(player.spawn_pending_shots(now))

        # update wrogów
        for e in enemies:
            e.update(px, py, dt)

        # kolizja wróg–gracz
        pr = player.rect()
        for e in enemies[:]:
            if e.rect().colliderect(pr):
                # jeśli i-frames zignorowana kolizja
                if player.is_invincible(now):
                    continue

                # odrzut
                push_all_enemies_back(player, enemies, base_strength=35.0)

                # efekty
                flash_until = now + 120
                shake_until = now + 220
                player.start_iframes(now, duration_ms=450)

                # dodge
                if random.random() < player.dodge_chance:
                    player.show_dodge_text(now, duration_ms=700)
                    enemies.remove(e)
                else:
                    player.hp -= 0.5
                    enemies.remove(e)
                    if player.hp <= 0:
                        game_over = True
                break

        # pociski / hit / knockback
        for p in projectiles[:]:
            p.update()
            for e in enemies[:]:
                if (
                    p.x < e.x + e.size and
                    p.x + p.size > e.x and
                    p.y < e.y + e.size and
                    p.y + p.size > e.y
                ):
                    px2, py2 = player.center()
                    e.add_knockback_from_point(px2, py2, 15.0 * player.knockback_multiplier)

                    if e.hit(p.damage):
                        enemies.remove(e)
                    projectiles.remove(p)
                    break

        # koniec fali - upgrade
        if (not enemies) and (not wave_queue):
            wave += 1
            choosing_upgrade = True
            rerolls_left = 1
            upgrade_choices = get_upgrade_choices(player, k=3)

            if not upgrade_choices:
                choosing_upgrade = False
                roll_rush_v_buff(player, now)
                wave_queue = build_wave_queue(wave)
                enemy_spawn_timer = 0
                enemy_spawn_interval = 600

    # DRAW
    ox, oy = get_shake_offset(now, shake_until, shake_strength)
    screen.blit(background, (ox, oy))

    for e in enemies:
        e.draw(screen)
    for p in projectiles:
        p.draw(screen)
    player.draw(screen)

    if now < flash_until:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 70))
        screen.blit(overlay, (0, 0))

    if now < player.dodge_text_until:
        dodge_surf = font.render("DODGE", True, (255, 255, 0))
        px, py = player.center()
        rect = dodge_surf.get_rect(center=(px + ox, py - 120 + oy))
        screen.blit(dodge_surf, rect)

    if now < player.buff_text_until and player.buff_text:
        buff_surf = font.render(player.buff_text, True, (255, 255, 0))
        px, py = player.center()
        rect = buff_surf.get_rect(center=(px + ox, py - 170 + oy))
        screen.blit(buff_surf, rect)

    # HUD: fala
    wave_surf = font.render(f"WAVE {wave}", True, (255, 255, 255))
    wave_rect = wave_surf.get_rect(topright=(WIDTH - 40, 30))
    screen.blit(wave_surf, wave_rect)

    draw_hearts(screen, 40, 30, player.hp, player.max_hp, full_heart, half_heart, empty_heart)

    # Upgrade screen
    if choosing_upgrade:
        upgrade_rects, reroll_rect = draw_upgrade_selection(screen, title_font, font, upgrade_choices, rerolls_left)

    # PAUSED overlay
    if paused and (not game_over) and (not choosing_upgrade):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        txt = pause_font.render("PAUSED", True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))

        hint = pause_hint_font.render("Press ESC to resume", True, (255, 255, 255))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60)))

    # Game over overlay
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))

        go_text = big_font.render("GAME OVER", True, (255, 255, 255))
        screen.blit(go_text, go_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 120)))

        pygame.draw.rect(screen, (255, 255, 255), restart_rect, border_radius=18)
        rtxt = font.render("RESTART", True, (0, 0, 0))
        screen.blit(rtxt, rtxt.get_rect(center=restart_rect.center))

    pygame.display.flip()

pygame.quit()
sys.exit()
