import random

UPGRADE_TREES = {
    "Impact": [
        "Damage +10%",
        "Damage +20%",
        "Damage +30%",
        "Damage +40%",
        "Shot number +2",
    ],
    "Rush": [
        "Fire rate +12%",
        "Fire rate +18%",
        "Fire rate +24%",
        "Fire rate +30%",
        "Each wave: 30% chance of +100% fire rate",
    ],
    "Health": [
        "+1/2 hearts",
        "+1 hearts",
        "+1 1/2 hearts",
        "+2 hearts",
        "Damage and fire +10% per 1/2 heart",
    ],
    "Critical": [
        "Critical chance +10%",
        "Critical chance +10% Fire rate +15%.",
        "Critical chance +15% & Critical damage +10%",
        "Critical chance +15% & Critical damage +15%",
        "Critical chance +15% & Critical damage +25%",
    ],
    "Knockback": [
        "Knockback +10%",
        "Knockback +15%",
        "Knockback +20%",
        "Knockback +25%",
        "Knockback on damage +100%",
    ],
    "Movement": [
        "Movement speed +20%",
        "Movement speed +10% & Dodge chance +15%",
        "Movement speed +15% & Dodge chance +15%",
        "Knockback on damage +100%",
        "Movement speed +15% & Dodge chance +20%",
    ],
}

MAX_LEVEL = 5

def get_next_upgrade(player, name: str):
    lvl = player.upgrade_levels.get(name, 0)
    if lvl >= MAX_LEVEL:
        return None
    nxt = lvl + 1
    return {"name": name, "level": nxt, "desc": UPGRADE_TREES[name][nxt - 1]}

def get_upgrade_choices(player, k=3):
    available = []
    for name in UPGRADE_TREES.keys():
        nxt = get_next_upgrade(player, name)
        if nxt is not None:
            available.append(nxt)

    if not available:
        return []

    random.shuffle(available)
    return available[:min(k, len(available))]

def apply_upgrade(player, upgrade):
    name = upgrade["name"]
    current = player.upgrade_levels.get(name, 0)
    if current >= MAX_LEVEL:
        return

    new_level = current + 1
    player.upgrade_levels[name] = new_level

    # ---- Impact ----
    if name == "Impact":
        if new_level in (1, 2, 3, 4):
            perc = [0.10, 0.20, 0.30, 0.40][new_level - 1]
            player.damage_multiplier *= (1.0 + perc)
        elif new_level == 5:
            player.shot_number += 2

    # ---- Rush ----
    if name == "Rush":
        if new_level in (1, 2, 3, 4):
            perc = [0.12, 0.18, 0.24, 0.30][new_level - 1]
            player.attack_speed_multiplier /= (1.0 + perc)
        elif new_level == 5:
            player.rush_v_unlocked = True

    # ---- Health ----
    if name == "Health":
        if new_level == 1:
            player.max_hp += 0.5
            player.hp = min(player.max_hp, player.hp + 0.5)
        elif new_level == 2:
            player.max_hp += 1.0
            player.hp = min(player.max_hp, player.hp + 1.0)
        elif new_level == 3:
            player.max_hp += 1.5
            player.hp = min(player.max_hp, player.hp + 1.5)
        elif new_level == 4:
            player.max_hp += 2.0
            player.hp = min(player.max_hp, player.hp + 2.0)
        elif new_level == 5:
            player.health_v_unlocked = True

    # ---- Critical ----
    if name == "Critical":
        if new_level == 1:
            player.crit_chance += 0.10
        elif new_level == 2:
            player.crit_chance += 0.10
            player.attack_speed_multiplier /= 1.15
        elif new_level == 3:
            player.crit_chance += 0.15
            player.crit_damage_multiplier *= 1.10
        elif new_level == 4:
            player.crit_chance += 0.15
            player.crit_damage_multiplier *= 1.15
        elif new_level == 5:
            player.crit_chance += 0.15
            player.crit_damage_multiplier *= 1.25

        player.crit_chance = max(0.0, min(1.0, player.crit_chance))

    # ---- Knockback ----
    if name == "Knockback":
        if new_level == 1:
            player.knockback_multiplier *= 1.10
        elif new_level == 2:
            player.knockback_multiplier *= 1.15
        elif new_level == 3:
            player.knockback_multiplier *= 1.20
        elif new_level == 4:
            player.knockback_multiplier *= 1.25
        elif new_level == 5:
            player.knockback_on_damage_multiplier *= 2.0  # +100%

    # ---- Movement ----
    if name == "Movement":
        if new_level == 1:
            player.move_speed_multiplier *= 1.20
        elif new_level == 2:
            player.move_speed_multiplier *= 1.10
            player.dodge_chance += 0.15
        elif new_level == 3:
            player.move_speed_multiplier *= 1.15
            player.dodge_chance += 0.15
        elif new_level == 4:
            player.knockback_on_damage_multiplier *= 2.0  # +100%
        elif new_level == 5:
            player.move_speed_multiplier *= 1.15
            player.dodge_chance += 0.20

        player.dodge_chance = max(0.0, min(1.0, player.dodge_chance))

def roll_rush_v_buff(player, now_ms=None):
    if not getattr(player, "rush_v_unlocked", False):
        player.temp_fire_rate_multiplier = 1.0
        return False

    activated = (random.random() < 0.30)
    player.temp_fire_rate_multiplier = 2.0 if activated else 1.0

    if activated and now_ms is not None:
        # tekst nad głową
        player.show_buff_text(now_ms, "+100% FIRE RATE", duration_ms=900)

    return activated
