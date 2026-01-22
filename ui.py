import pygame

_IMAGE_CACHE = {}

def _load_image(path: str):
    if path not in _IMAGE_CACHE:
        try:
            _IMAGE_CACHE[path] = pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            _IMAGE_CACHE[path] = None
    return _IMAGE_CACHE[path]

def _scale_to_fit(img, w, h):
    #skalowanie
    if img is None:
        return None
    iw, ih = img.get_size()
    if iw <= 0 or ih <= 0:
        return None
    scale = min(w / iw, h / ih)
    nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
    return pygame.transform.smoothscale(img, (nw, nh))

def _draw_text_center(screen, font, text, center_xy, color=(255, 255, 255), shadow=True, shadow_offset=(3, 3)):
    if shadow:
        s = font.render(text, True, (0, 0, 0))
        r = s.get_rect(center=(center_xy[0] + shadow_offset[0], center_xy[1] + shadow_offset[1]))
        screen.blit(s, r)
    t = font.render(text, True, color)
    tr = t.get_rect(center=center_xy)
    screen.blit(t, tr)

def draw_upgrade_selection(screen, title_font, font, upgrades, rerolls_left):
    UPGRADE_IMAGES = {
        "Impact": "impact.png",
        "Rush": "rush.png",
        "Critical": "crit.png",
        "Knockback": "knockback.png",
        "Movement": "movement.png",
        "Health": "health.png",
    }
    REROLL_IMAGE = "reroll.png"

    # overlay
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    screen.blit(overlay, (0, 0))

    _draw_text_center(screen, title_font, "CHOOSE UPGRADE", (screen.get_width() // 2, 140), color=(255, 255, 255))
    tile_w, tile_h = 360, 240
    gap = 110
    total_w = 3 * tile_w + 2 * gap
    start_x = screen.get_width() // 2 - total_w // 2
    y_img = 300
    mx, my = pygame.mouse.get_pos()
    hovered_desc = None
    rects = []

    # hover zoom
    hover_zoom = 1.08
    name_y_offset = 38 #napis nad karta

    for i, up in enumerate(upgrades):
        x = start_x + i * (tile_w + gap)

        # klik rect nazwa + obrazek
        click_rect = pygame.Rect(x, y_img - 70, tile_w, tile_h + 90)
        img_rect = pygame.Rect(x, y_img, tile_w, tile_h)

        # czy hover
        is_hover = click_rect.collidepoint(mx, my)
        if is_hover:
            hovered_desc = up["desc"]

        # nazwa
        name_line = f"{up['name']} {up['level']}"
        _draw_text_center(
            screen,
            font,
            name_line,
            (img_rect.centerx, y_img - name_y_offset),
            color=(255, 255, 255),
            shadow=True
        )

        # obrazek
        img_path = UPGRADE_IMAGES.get(up["name"])
        img = _load_image(img_path) if img_path else None

        if img is not None:
            # dopasuj do kafla
            base = _scale_to_fit(img, img_rect.width, img_rect.height)
            if base is not None:
                # hover
                if is_hover:
                    bw, bh = base.get_size()
                    zw, zh = int(bw * hover_zoom), int(bh * hover_zoom)
                    base = pygame.transform.smoothscale(base, (zw, zh))

                srect = base.get_rect(center=img_rect.center)
                screen.blit(base, srect)
        else:
            # placeholder
            placeholder = pygame.Surface((img_rect.width, img_rect.height), pygame.SRCALPHA)
            placeholder.fill((255, 255, 255, 30))
            screen.blit(placeholder, img_rect.topleft)

        rects.append(click_rect)

    # --- REROLL
    reroll_font = pygame.font.Font("font.ttf", 56)

    # odstęp między kaflami a reroll
    reroll_img_rect = pygame.Rect(0, 0, 220, 140)
    reroll_img_rect.center = (screen.get_width() // 2, y_img + tile_h + 170)

    reroll_click_rect = pygame.Rect(
        reroll_img_rect.x - 40,
        reroll_img_rect.y - 80,
        reroll_img_rect.width + 80,
        reroll_img_rect.height + 120
    )

    # napis nad reroll
    _draw_text_center(
        screen,
        reroll_font,
        f"REROLL ({rerolls_left})",
        (reroll_img_rect.centerx, reroll_img_rect.y - 35),
        color=(255, 255, 255),
        shadow=True
    )

    # obrazek reroll
    rimg = _load_image(REROLL_IMAGE)
    if rimg is not None:
        base = _scale_to_fit(rimg, reroll_img_rect.width, reroll_img_rect.height)
        if base is not None:
            # hover
            is_hover_reroll = reroll_click_rect.collidepoint(mx, my) and rerolls_left > 0
            if is_hover_reroll:
                bw, bh = base.get_size()
                base = pygame.transform.smoothscale(base, (int(bw * 1.06), int(bh * 1.06)))
            srect = base.get_rect(center=reroll_img_rect.center)
            screen.blit(base, srect)
    else:
        placeholder = pygame.Surface((reroll_img_rect.width, reroll_img_rect.height), pygame.SRCALPHA)
        placeholder.fill((255, 255, 255, 30))
        screen.blit(placeholder, reroll_img_rect.topleft)

    # obrazek reroll
    rimg = _load_image(REROLL_IMAGE)
    if rimg is not None:
        base = _scale_to_fit(rimg, reroll_img_rect.width, reroll_img_rect.height)
        if base is not None:
            is_hover_reroll = reroll_click_rect.collidepoint(mx, my) and rerolls_left > 0
            if is_hover_reroll:
                bw, bh = base.get_size()
                base = pygame.transform.smoothscale(base, (int(bw * 1.06), int(bh * 1.06)))
            srect = base.get_rect(center=reroll_img_rect.center)
            screen.blit(base, srect)

            # jeśli brak rerolli przyciemnienie
            if rerolls_left <= 0:
                dark = pygame.Surface((srect.width, srect.height), pygame.SRCALPHA)
                dark.fill((0, 0, 0, 170))
                screen.blit(dark, srect.topleft)
    else:
        pass

    # opis na dole
    if hovered_desc is None:
        hovered_desc = "Hover an upgrade to see its description"
    _draw_text_center(
        screen,
        font,
        hovered_desc,
        (screen.get_width() // 2, screen.get_height() - 70),
        color=(255, 255, 255),
        shadow=True
    )

    return rects, reroll_click_rect