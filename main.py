#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

import pygame

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
W, H = 960, 540
FPS = 60
try:
    from android.storage import app_storage_path
    IS_ANDROID = True
    SAVE_PATH = Path(app_storage_path()) / "sauvegarde_abime.json"
except (ImportError, ModuleNotFoundError):
    IS_ANDROID = False
    SAVE_PATH = Path(__file__).with_name("sauvegarde_abime.json")

C = {
    "ink": (10, 13, 26),
    "white": (236, 244, 255),
    "muted": (147, 164, 190),
    "cyan": (95, 231, 232),
    "blue": (79, 135, 255),
    "violet": (175, 119, 255),
    "gold": (255, 210, 112),
    "red": (255, 105, 126),
    "green": (120, 232, 164),
}

ROOMS = {
    "sanctuaire": {
        "name": "Le Sanctuaire noyé", "coord": (0, 0), "theme": "sanctuary",
        "desc": "Là où le voyage commence.",
        "doors": {"E": ("galerie", None), "N": ("jardin", "DASH")},
        "platforms": [(110, 405, 180, 18), (360, 330, 150, 18), (650, 400, 190, 18)],
        "hazards": [], "enemies": [], "pickups": [
            ("shard_s1", "shard", 420, 280), ("shard_s2", "shard", 700, 350),
        ], "shrine": (180, 450),
    },
    "galerie": {
        "name": "La Galerie fendue", "coord": (1, 0), "theme": "gallery",
        "desc": "Des statues veillent sous la poussière.",
        "doors": {"W": ("sanctuaire", None), "E": ("forge", "DASH"), "N": ("archives", None)},
        "platforms": [(100, 420, 170, 18), (330, 355, 160, 18), (590, 300, 170, 18), (760, 420, 100, 18)],
        "hazards": [(390, 484, 160, 16)], "enemies": [
            ("crawler", 520, 480, 450, 690, "g1"), ("wisp", 760, 240, 690, 850, "g2"),
        ], "pickups": [("shard_g1", "shard", 190, 375), ("relic_g1", "relic", 675, 255)],
        "shrine": None,
    },
    "archives": {
        "name": "Les Archives astrales", "coord": (1, -1), "theme": "archives",
        "desc": "Un pouvoir dort entre les pages de pierre.",
        "doors": {"S": ("galerie", None), "E": ("passerelle", "DOUBLE")},
        "platforms": [(65, 420, 150, 18), (280, 360, 145, 18), (510, 300, 150, 18), (735, 385, 160, 18)],
        "hazards": [(280, 484, 170, 16)], "enemies": [
            ("wisp", 300, 260, 220, 430, "a1"), ("crawler", 690, 480, 620, 830, "a2"),
        ], "pickups": [("ability_dash", "DASH", 480, 250), ("shard_a1", "shard", 820, 345)],
        "shrine": None,
        "breakables": [("mur_secret", 875, 300, 42, 88)],
    },
    "forge": {
        "name": "La Forge silencieuse", "coord": (2, 0), "theme": "forge",
        "desc": "La chaleur a quitté les machines depuis longtemps.",
        "doors": {"W": ("galerie", None), "N": ("passerelle", "DOUBLE")},
        "platforms": [(90, 420, 150, 18), (330, 365, 150, 18), (575, 305, 160, 18), (760, 420, 120, 18)],
        "hazards": [(300, 484, 170, 16), (615, 484, 120, 16)], "enemies": [
            ("crawler", 480, 480, 400, 560, "f1"), ("turret", 760, 250, 710, 850, "f2"),
        ], "pickups": [("ability_double", "DOUBLE", 490, 255), ("shard_f1", "shard", 185, 380)],
        "shrine": (145, 450),
    },
    "jardin": {
        "name": "Le Jardin de verre", "coord": (0, -1), "theme": "garden",
        "desc": "Les fleurs brillent encore dans le noir.",
        "doors": {"S": ("sanctuaire", "DASH"), "E": ("archives", None)},
        "platforms": [(70, 420, 175, 18), (310, 350, 140, 18), (560, 285, 170, 18), (765, 420, 130, 18)],
        "hazards": [(420, 484, 130, 16)], "enemies": [
            ("wisp", 255, 255, 180, 350, "j1"), ("wisp", 690, 210, 600, 820, "j2"),
        ], "pickups": [("ability_bolt", "BOLT", 485, 230), ("shard_j1", "shard", 815, 365),
                       ("relic_j1", "relic", 130, 380)], "shrine": None,
    },
    "passerelle": {
        "name": "La Passerelle brisée", "coord": (2, -1), "theme": "bridge",
        "desc": "Le vide murmure sous tes pas.",
        "doors": {"W": ("archives", "DOUBLE"), "S": ("forge", "DOUBLE"), "E": ("abime", None)},
        "platforms": [(80, 420, 130, 18), (270, 350, 140, 18), (500, 290, 150, 18), (745, 365, 130, 18)],
        "hazards": [(215, 484, 400, 16)], "enemies": [
            ("crawler", 650, 480, 590, 760, "p1"), ("wisp", 390, 205, 320, 470, "p2"),
        ], "pickups": [("shard_p1", "shard", 340, 310), ("shard_p2", "shard", 820, 325)],
        "shrine": None,
    },
    "abime": {
        "name": "L'Abîme suspendu", "coord": (3, -1), "theme": "abyss",
        "desc": "Une lumière ancienne pulse au loin.",
        "doors": {"W": ("passerelle", None), "N": ("coeur", "BOLT")},
        "platforms": [(60, 420, 160, 18), (300, 355, 150, 18), (550, 300, 150, 18), (770, 410, 125, 18)],
        "hazards": [(220, 484, 320, 16), (700, 484, 150, 16)], "enemies": [
            ("turret", 330, 245, 280, 400, "b1"), ("wisp", 720, 205, 650, 830, "b2"),
        ], "pickups": [("relic_b1", "relic", 625, 260), ("shard_b1", "shard", 820, 365)],
        "shrine": None,
    },
    "coeur": {
        "name": "Le Cœur du prisme", "coord": (3, -2), "theme": "heart",
        "desc": "La source de la lumière attend son dernier défi.",
        "doors": {"S": ("abime", "BOLT")},
        "platforms": [(0, 500, 385, 40), (575, 500, 385, 40), (250, 390, 115, 16), (600, 390, 115, 16)],
        "hazards": [], "enemies": [], "pickups": [("shard_c1", "shard", 170, 455)],
        "shrine": None, "boss": True,
    },
}


# -----------------------------------------------------------------------------
# Grande campagne : 48 salles supplémentaires réparties en six régions.
# Elles sont construites comme des salles de plateforme distinctes, avec
# rencontres, secrets, autels et fragments persistants.
# ----------------------------------------------------------------------------
REGIONS = [
    ("Les Mines englouties", "gallery", (22, 35, 55)),
    ("La Sylve luminescente", "garden", (12, 42, 37)),
    ("Les Fours oubliés", "forge", (55, 25, 30)),
    ("La Bibliothèque inversée", "archives", (19, 30, 60)),
    ("Les Failles du firmament", "bridge", (18, 27, 54)),
    ("Le Royaume sans aube", "abyss", (24, 15, 43)),
]
ROOM_NAMES = [
    ["Galerie des mineurs", "Puits des lanternes", "Rails brisés", "Dortoir noyé", "Citerne ancienne", "Veine de cristal", "Salle des foreuses", "Ascenseur effondré"],
    ["Lisière chantante", "Serre oubliée", "Marais de verre", "Nid des lucioles", "Bosquet inversé", "Racines profondes", "Étang suspendu", "Cœur des spores"],
    ["Atelier désert", "Conduits brûlants", "Fonderie rouge", "Réserve de charbon", "Moteur central", "Galerie des chaînes", "Four colossal", "Chambre des scories"],
    ["Rayonnage infini", "Salle des cartes", "Scriptorium", "Observatoire", "Archives scellées", "Escalier mouvant", "Salle des astres", "Index interdit"],
    ["Pont des exilés", "Tour foudroyée", "Balcons du vide", "Nef suspendue", "Précipice bleu", "Clocher brisé", "Passage des vents", "Porte céleste"],
    ["Plaines cendrées", "Temple éteint", "Canyon noir", "Prison du prisme", "Jardin de cendres", "Palais fracturé", "Antichambre du néant", "Dernier seuil"],
]

_extra_ids = []
for _region, (_region_name, _theme, _accent) in enumerate(REGIONS):
    for _local in range(8):
        _idx = _region * 8 + _local
        _rid = f"profondeurs_{_idx:02d}"
        _extra_ids.append(_rid)
        _row = 1 + _idx // 8
        _col = _idx % 8
        if _row % 2 == 0:
            _col = 7 - _col
        _left = _extra_ids[_idx - 1] if _idx else "sanctuaire"
        _right = f"profondeurs_{_idx + 1:02d}" if _idx < 47 else "sanctuaire"
        _doors = {"W": (_left, None), "E": (_right, None)}
        if _idx in (7, 15, 23, 31, 39):
            _doors["E"] = (_right, ("DASH", "DOUBLE", "BOLT", "DOUBLE", "BOLT")[(7,15,23,31,39).index(_idx)])
        _base_y = 335 + (_local % 3) * 18
        _platforms = [
            (70, 420, 145, 18), (275, _base_y, 145, 18),
            (500, 285 + (_local % 2) * 35, 145, 18), (735, 410, 150, 18),
        ]
        _hazards = [] if _local in (0, 4) else [(410, 484, 135 + (_local % 3) * 25, 16)]
        _enemy_kind = ("crawler", "wisp", "turret")[( _idx + _region) % 3]
        _enemies = [(_enemy_kind, 470, 470 if _enemy_kind == "crawler" else 250,
                     390, 610, f"e{_idx}_a")]
        if _local in (2, 5, 7):
            _enemies.append(("wisp", 760, 220, 680, 850, f"e{_idx}_b"))
        _pickups = [
            (f"shard_extra_{_idx}_a", "shard", 175 + (_idx % 4) * 12, 375),
            (f"shard_extra_{_idx}_b", "shard", 790, 355),
        ]
        if _local in (1, 5):
            _pickups.append((f"relic_extra_{_idx}", "relic", 565, 245))
        if _local == 3:
            _pickups.append((f"heart_extra_{_idx}", "heart", 840, 360))
        _shrine = (115, 450) if _local in (0, 4) else None
        _breakables = [(f"secret_wall_{_idx}", 875, 300, 42, 88)] if _local in (2, 6) else []
        ROOMS[_rid] = {
            "name": f"{_region_name} · {ROOM_NAMES[_region][_local]}",
            "coord": (_col, _row), "theme": _theme,
            "desc": f"{_region_name} : une nouvelle zone à explorer.",
            "doors": _doors, "platforms": _platforms, "hazards": _hazards,
            "enemies": _enemies, "pickups": _pickups, "shrine": _shrine,
            "breakables": _breakables,
            "boss": "mini" if _local == 7 else False,
        }

# La campagne étendue se rejoint depuis le sanctuaire de départ.
ROOMS["sanctuaire"]["doors"]["W"] = (_extra_ids[0], None)


THEMES = {
    "sanctuary": ((14, 27, 48), (31, 65, 83), (63, 177, 178)),
    "gallery": ((21, 19, 43), (56, 43, 76), (164, 119, 208)),
    "archives": ((13, 23, 49), (35, 58, 97), (105, 178, 244)),
    "forge": ((35, 20, 29), (85, 40, 42), (255, 133, 91)),
    "garden": ((12, 35, 38), (32, 78, 70), (115, 239, 178)),
    "bridge": ((15, 21, 43), (45, 62, 96), (111, 183, 255)),
    "abyss": ((9, 10, 29), (43, 28, 72), (181, 115, 255)),
    "heart": ((35, 12, 33), (94, 25, 62), (255, 112, 159)),
}

ABILITY_INFO = {
    "DASH": ("Élan spectral", "Une impulsion rapide dans la direction choisie.", C["cyan"]),
    "DOUBLE": ("Ailes de verre", "Permet un second saut en plein air.", C["gold"]),
    "BOLT": ("Éclat astral", "Lance un projectile magique. Dépense 1 énergie.", C["violet"]),
}

# PNJ et quêtes secondaires persistantes. Les positions sont exprimées dans la salle.
NPCS = {
    "sanctuaire": {"name": "Mira, la cartographe", "x": 350, "y": 455, "quest": "q_shards",
                   "intro": ["Je dessinais les chemins avant que le Prisme ne se brise.",
                             "Rapporte-moi 8 éclats de verre : je pourrai réparer ta boussole."],
                   "done": ["Tu as retrouvé les éclats ! La boussole reconnaît à nouveau les passages.",
                            "Prends ce cœur ancien. Il te donnera davantage de force."],
                   "need": 8},
    "profondeurs_10": {"name": "Orin, le bibliothécaire", "x": 500, "y": 455, "quest": "q_relics",
                       "intro": ["Les reliques gardent la mémoire du monde.",
                                 "Trouve-en 4 et je te confierai une réserve d'énergie."],
                       "done": ["Quatre souvenirs réunis… Les archives se souviennent de toi.",
                                "Accepte ces éclats et cette énergie pour poursuivre."],
                       "need": 4},
    "profondeurs_28": {"name": "Sélène, la veilleuse", "x": 500, "y": 455, "quest": "q_hunters",
                       "intro": ["Les créatures gagnent du terrain dans les galeries.",
                                 "Écarte 10 gardiens et je rallumerai le phare du royaume."],
                       "done": ["Les galeries respirent enfin. Le phare peut briller à nouveau.",
                                "Tu as gagné une amélioration de santé."],
                       "need": 10},
}

# -----------------------------------------------------------------------------
# Outils graphiques
# -----------------------------------------------------------------------------
def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def lerp(a, b, t):
    return a + (b - a) * t


def font(size, bold=False):
    return pygame.font.SysFont("georgia" if size >= 28 else "arial", size, bold=bold)


def text(surf, value, pos, size=18, color=C["white"], bold=False, center=False):
    img = font(size, bold).render(str(value), True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surf.blit(img, rect)
    return rect


def text_right(surf, value, right, y, size=18, color=C["white"], bold=False):
    img = font(size, bold).render(str(value), True, color)
    rect = img.get_rect(topright=(right, y))
    surf.blit(img, rect)
    return rect


def glow_circle(surf, pos, radius, color, alpha=80):
    r = max(2, int(radius))
    layer = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
    pygame.draw.circle(layer, (*color, alpha), (r * 2, r * 2), r * 2)
    pygame.draw.circle(layer, (*color, min(255, alpha + 70)), (r * 2, r * 2), r)
    surf.blit(layer, (int(pos[0] - r * 2), int(pos[1] - r * 2)), special_flags=pygame.BLEND_PREMULTIPLIED)


def draw_panel(surf, rect, fill=(8, 13, 28, 225), border=(111, 164, 203, 150), radius=14):
    layer = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(layer, fill, layer.get_rect(), border_radius=radius)
    pygame.draw.rect(layer, border, layer.get_rect(), 2, border_radius=radius)
    surf.blit(layer, rect.topleft)


def draw_heart(surf, x, y, filled=True, scale=1.0):
    r = int(8 * scale)
    col = C["red"] if filled else (65, 72, 94)
    points = [(x, y + r), (x - r, y), (x - r, y - r // 2), (x - r // 2, y - r),
              (x, y - r // 3), (x + r // 2, y - r), (x + r, y - r // 2), (x + r, y)]
    pygame.draw.polygon(surf, col, points)
    pygame.draw.polygon(surf, (255, 220, 225), points, 1)


# -----------------------------------------------------------------------------
# Monde et objets
# -----------------------------------------------------------------------------
@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    friendly: bool
    damage: int = 1
    life: float = 3.0
    radius: int = 8

    @property
    def rect(self):
        return pygame.Rect(int(self.x - self.radius), int(self.y - self.radius), self.radius * 2, self.radius * 2)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, surf):
        col = C["violet"] if self.friendly else C["red"]
        glow_circle(surf, (self.x, self.y), self.radius + 6, col, 48)
        pygame.draw.circle(surf, col, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, C["white"], (int(self.x - 2), int(self.y - 2)), max(2, self.radius // 3))


class Enemy:
    def __init__(self, kind, x, y, left, right, ident):
        self.kind = kind
        self.x, self.y = float(x), float(y)
        self.left, self.right = float(left), float(right)
        self.ident = ident
        self.direction = -1
        self.hp = 2 if kind == "crawler" else 3
        self.dead = False
        self.t = random.random() * 5
        self.shoot = 1.1 + random.random()
        self.hurt_flash = 0
        self.w = 36 if kind != "turret" else 42
        self.h = 28 if kind == "crawler" else (34 if kind == "wisp" else 45)

    @property
    def rect(self):
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - self.h / 2), self.w, self.h)

    def update(self, dt, game):
        if self.dead:
            return
        self.t += dt
        self.hurt_flash = max(0, self.hurt_flash - dt)
        if self.kind == "crawler":
            self.x += self.direction * 75 * dt
            if self.x < self.left or self.x > self.right:
                self.direction *= -1
                self.x = clamp(self.x, self.left, self.right)
        elif self.kind == "wisp":
            self.x += self.direction * 48 * dt
            if self.x < self.left or self.x > self.right:
                self.direction *= -1
            self.y += math.sin(self.t * 2.4) * 32 * dt
        elif self.kind == "turret":
            self.shoot -= dt
            if self.shoot <= 0 and abs(game.player.rect.centerx - self.x) < 520:
                dx = game.player.rect.centerx - self.x
                dy = game.player.rect.centery - self.y
                length = max(1, math.hypot(dx, dy))
                game.projectiles.append(Projectile(self.x, self.y, dx / length * 245, dy / length * 245, False, 1, 4, 7))
                self.shoot = 2.2
        if self.rect.colliderect(game.player.rect):
            game.player.hurt(1, game)

    def hit(self, damage, game):
        self.hp -= damage
        self.hurt_flash = 0.13
        if self.hp <= 0:
            self.dead = True
            game.killed.add(self.ident)
            if random.random() < 0.55:
                game.player.mana = min(game.player.max_mana, game.player.mana + 1)
            game.spawn_particles(self.x, self.y, C["cyan"], 12)
            game.toast("Créature dissipée · + énergie possible", 1.4)

    def draw(self, surf):
        if self.dead:
            return
        rect = self.rect
        col = C["white"] if self.hurt_flash else (C["gold"] if self.kind == "turret" else (C["violet"] if self.kind == "wisp" else (90, 213, 188)))
        glow_circle(surf, rect.center, 21, col, 34)
        if self.kind == "crawler":
            pygame.draw.ellipse(surf, (18, 25, 45), rect.move(0, 5))
            pygame.draw.ellipse(surf, col, rect)
            pygame.draw.ellipse(surf, (19, 26, 45), (rect.x + 7, rect.y + 9, 6, 6))
            pygame.draw.ellipse(surf, (19, 26, 45), (rect.x + 23, rect.y + 9, 6, 6))
        elif self.kind == "wisp":
            pygame.draw.circle(surf, col, rect.center, 15)
            pygame.draw.circle(surf, (28, 28, 54), (rect.centerx - 5, rect.centery), 3)
            pygame.draw.circle(surf, (28, 28, 54), (rect.centerx + 5, rect.centery), 3)
            pygame.draw.arc(surf, (*col,), rect.inflate(12, 14), math.pi * 0.1, math.pi * 0.9, 3)
        else:
            pygame.draw.rect(surf, (47, 35, 51), rect, border_radius=9)
            pygame.draw.rect(surf, col, rect, 3, border_radius=9)
            pygame.draw.circle(surf, col, (rect.centerx, rect.y + 12), 6)
            pygame.draw.line(surf, col, (rect.left + 5, rect.bottom - 5), (rect.right - 5, rect.bottom - 5), 3)


class Boss:
    def __init__(self, ident="coeur"):
        self.ident = ident
        self.x, self.y = 690.0, 418.0
        self.names = {
            "profondeurs_07": "LA FOREUSE DES MINES",
            "profondeurs_15": "LA REINE DES SPORES",
            "profondeurs_23": "LE FORGERON CENDRÉ",
            "profondeurs_31": "LE SCRIBE SANS VISAGE",
            "profondeurs_39": "LE VEILLEUR DU VIDE",
            "profondeurs_47": "LE PRINCE SANS AUBE",
            "coeur": "LE GARDIEN DU PRISME",
        }
        self.max_hp = 12 if ident != "coeur" else 24
        self.hp = self.max_hp
        self.tint = {
            "profondeurs_07": (176, 135, 94), "profondeurs_15": (90, 194, 143),
            "profondeurs_23": (226, 103, 73), "profondeurs_31": (105, 151, 224),
            "profondeurs_39": (116, 190, 255), "profondeurs_47": (157, 91, 190),
            "coeur": (173, 81, 133),
        }.get(ident, (173, 81, 133))
        self.t = 0.0
        self.shot_timer = 1.1
        self.charge_timer = 3.2
        self.charge = 0.0
        self.direction = -1
        self.flash = 0.0
        self.dead = False

    @property
    def rect(self):
        return pygame.Rect(int(self.x - 48), int(self.y - 62), 96, 124)

    def update(self, dt, game):
        if self.dead:
            return
        self.t += dt
        self.flash = max(0, self.flash - dt)
        target = game.player.rect.centerx
        if self.charge > 0:
            self.charge -= dt
            self.x += self.direction * 390 * dt
            if self.x < 430 or self.x > 835:
                self.direction *= -1
                self.charge = 0
        else:
            self.x += math.sin(self.t * 0.8) * 28 * dt
            self.shot_timer -= dt
            self.charge_timer -= dt
            if self.shot_timer <= 0:
                dx = target - self.x
                dy = game.player.rect.centery - (self.y - 24)
                length = max(1, math.hypot(dx, dy))
                game.projectiles.append(Projectile(self.x, self.y - 25, dx / length * 285, dy / length * 285,
                                                   False, 1, 4, 10))
                self.shot_timer = 1.45
            if self.charge_timer <= 0:
                self.direction = 1 if target > self.x else -1
                self.charge = 0.62
                self.charge_timer = 3.7
                game.toast("Le Gardien prépare une charge !", 1.2)
        if self.rect.colliderect(game.player.rect):
            game.player.hurt(1, game)

    def hit(self, damage, game):
        if self.dead:
            return
        self.hp -= damage
        self.flash = 0.15
        game.spawn_particles(self.x + random.randint(-25, 25), self.y - 20, C["red"], 8)
        if self.hp <= 0:
            self.dead = True
            if self.ident == "coeur":
                game.boss_defeated = True
                game.spawn_particles(self.x, self.y - 20, C["gold"], 60)
                game.save()
                game.state = "victory"
            else:
                game.defeated_bosses.add(self.ident)
                game.spawn_particles(self.x, self.y - 20, C["gold"], 38)
                game.shards += 5
                game.toast("Gardien vaincu ! +5 éclats", 2.5)
                game.save()

    def draw(self, surf):
        if self.dead:
            return
        r = self.rect
        body = C["white"] if self.flash else self.tint
        glow_circle(surf, (self.x, self.y - 22), 62, self.tint, 40)
        pygame.draw.ellipse(surf, (20, 12, 35), (r.x + 6, r.y + 30, r.w - 12, r.h - 20))
        pygame.draw.ellipse(surf, body, (r.x + 10, r.y + 22, r.w - 20, r.h - 28))
        pygame.draw.polygon(surf, (173, 81, 133), [(r.x + 20, r.y + 42), (r.x - 8, r.y + 5),
                                                   (r.x + 35, r.y + 24), (r.centerx, r.y - 15),
                                                   (r.right - 35, r.y + 24), (r.right + 8, r.y + 5),
                                                   (r.right - 20, r.y + 42)])
        pygame.draw.circle(surf, (255, 194, 214), (int(self.x), int(self.y - 15)), 17)
        pygame.draw.circle(surf, (40, 14, 43), (int(self.x - 6), int(self.y - 15)), 4)
        pygame.draw.circle(surf, (40, 14, 43), (int(self.x + 6), int(self.y - 15)), 4)
        pygame.draw.polygon(surf, (40, 14, 43), [(self.x - 8, self.y + 25), (self.x, self.y + 35), (self.x + 8, self.y + 25)])


class Pickup:
    def __init__(self, ident, kind, x, y):
        self.ident, self.kind = ident, kind
        self.x, self.y = float(x), float(y)
        self.t = random.random() * 5

    @property
    def rect(self):
        return pygame.Rect(int(self.x - 16), int(self.y - 18), 32, 36)

    def update(self, dt):
        self.t += dt

    def draw(self, surf):
        bob = math.sin(self.t * 2.2) * 5
        x, y = int(self.x), int(self.y + bob)
        if self.kind in ABILITY_INFO:
            col = ABILITY_INFO[self.kind][2]
            glow_circle(surf, (x, y), 29, col, 58)
            pygame.draw.polygon(surf, col, [(x, y - 21), (x + 16, y), (x, y + 21), (x - 16, y)])
            pygame.draw.polygon(surf, C["white"], [(x, y - 12), (x + 8, y), (x, y + 12), (x - 8, y)], 2)
            label = {"DASH": "D", "DOUBLE": "II", "BOLT": "✦"}[self.kind]
            text(surf, label, (x, y), 14, (20, 28, 48), True, True)
        elif self.kind == "heart":
            glow_circle(surf, (x, y), 20, C["red"], 45)
            pygame.draw.polygon(surf, C["red"], [(x, y + 13), (x - 14, y - 2), (x - 13, y - 10),
                                                  (x - 5, y - 14), (x, y - 7), (x + 5, y - 14),
                                                  (x + 13, y - 10), (x + 14, y - 2)])
        elif self.kind == "shard":
            glow_circle(surf, (x, y), 17, C["cyan"], 34)
            pygame.draw.polygon(surf, C["cyan"], [(x, y - 11), (x + 8, y - 2), (x + 3, y + 11), (x - 8, y + 3)])
            pygame.draw.polygon(surf, C["white"], [(x, y - 7), (x + 4, y - 1), (x, y + 5)], 1)
        else:
            glow_circle(surf, (x, y), 21, C["gold"], 45)
            pygame.draw.polygon(surf, C["gold"], [(x, y - 15), (x + 13, y - 5), (x + 9, y + 13),
                                                   (x - 9, y + 13), (x - 13, y - 5)])
            pygame.draw.polygon(surf, (255, 245, 195), [(x, y - 8), (x + 5, y - 2), (x, y + 7), (x - 5, y - 2)])


# -----------------------------------------------------------------------------
# Joueur
# -----------------------------------------------------------------------------
class Player:
    def __init__(self, x=170, y=450):
        self.rect = pygame.Rect(int(x), int(y), 30, 44)
        self.vx = self.vy = 0.0
        self.speed = 285
        self.gravity = 1450
        self.jump_power = 585
        self.on_ground = False
        self.coyote = 0.0
        self.jump_buffer = 0.0
        self.facing = 1
        self.health = 5
        self.max_health = 5
        self.mana = 3
        self.max_mana = 4
        self.abilities = set()
        self.dash_time = 0.0
        self.dash_cd = 0.0
        self.dash_dir = 1
        self.air_jumps = 0
        self.attack_time = 0.0
        self.attack_cd = 0.0
        self.attack_hit = set()
        self.cast_cd = 0.0
        self.invuln = 0.0
        self.anim = 0.0
        self.last_safe = (170, 450)

    def hurt(self, amount, game):
        if self.invuln > 0 or self.dash_time > 0:
            return
        self.health -= amount
        self.invuln = 1.15
        self.vy = -280
        self.vx = -self.facing * 190
        game.spawn_particles(self.rect.centerx, self.rect.centery, C["red"], 12)
        if self.health <= 0:
            game.respawn()

    def attack_rect(self):
        w, h = 62, 48
        x = self.rect.right - 4 if self.facing > 0 else self.rect.left - w + 4
        return pygame.Rect(x, self.rect.centery - h // 2, w, h)

    def update(self, dt, game, inp):
        self.anim += dt
        self.invuln = max(0, self.invuln - dt)
        self.dash_cd = max(0, self.dash_cd - dt)
        self.attack_cd = max(0, self.attack_cd - dt)
        self.cast_cd = max(0, self.cast_cd - dt)
        self.attack_time = max(0, self.attack_time - dt)
        self.dash_time = max(0, self.dash_time - dt)
        self.jump_buffer = max(0, self.jump_buffer - dt)
        if inp["jump_pressed"]:
            self.jump_buffer = 0.14
        if inp["attack_pressed"] and self.attack_cd <= 0:
            self.attack_time = 0.18
            self.attack_cd = 0.34
            self.attack_hit.clear()
        if inp["cast_pressed"] and "BOLT" in self.abilities and self.cast_cd <= 0 and self.mana > 0:
            self.mana -= 1
            self.cast_cd = 0.42
            game.projectiles.append(Projectile(self.rect.centerx + self.facing * 22, self.rect.centery - 4,
                                               self.facing * 510, 0, True, 2, 2.0, 9))
            game.spawn_particles(self.rect.centerx + self.facing * 25, self.rect.centery, C["violet"], 5)
        if inp["dash_pressed"] and "DASH" in self.abilities and self.dash_cd <= 0:
            direction = inp["axis"] if inp["axis"] else self.facing
            self.dash_dir = 1 if direction > 0 else -1
            self.facing = self.dash_dir
            self.dash_time = 0.19
            self.dash_cd = 0.72
            self.vx = self.dash_dir * 760
            self.vy = 0
            game.spawn_particles(self.rect.centerx, self.rect.centery, C["cyan"], 8)

        if self.dash_time > 0:
            self.vx = self.dash_dir * 760
            self.vy = 0
        else:
            axis = inp["axis"]
            if axis:
                self.vx = axis * self.speed
                self.facing = 1 if axis > 0 else -1
            else:
                self.vx *= 0.78 ** (dt * 60)
                if abs(self.vx) < 8:
                    self.vx = 0
            self.vy = min(930, self.vy + self.gravity * dt)

        # Collision horizontale
        self.rect.x += int(self.vx * dt)
        for p in game.current_platforms():
            if self.rect.colliderect(p):
                if self.vx > 0:
                    self.rect.right = p.left
                elif self.vx < 0:
                    self.rect.left = p.right
                self.vx = 0

        # Collision verticale
        old_bottom = self.rect.bottom
        self.rect.y += int(self.vy * dt)
        self.on_ground = False
        for p in game.current_platforms():
            if self.rect.colliderect(p):
                if self.vy > 0 and old_bottom <= p.top + 10:
                    self.rect.bottom = p.top
                    self.vy = 0
                    self.on_ground = True
                    self.air_jumps = 0
                elif self.vy < 0:
                    self.rect.top = p.bottom
                    self.vy = 0
        if self.on_ground:
            self.coyote = 0.11
        else:
            self.coyote = max(0, self.coyote - dt)
        if self.jump_buffer > 0:
            if self.on_ground or self.coyote > 0:
                self.vy = -self.jump_power
                self.on_ground = False
                self.coyote = 0
                self.jump_buffer = 0
            elif "DOUBLE" in self.abilities and self.air_jumps < 1:
                self.vy = -self.jump_power * 0.92
                self.air_jumps += 1
                self.jump_buffer = 0
                game.spawn_particles(self.rect.centerx, self.rect.bottom, C["gold"], 8)

        # Limites de salle hors portes
        if self.rect.left < 0 and "W" not in game.room["doors"]:
            self.rect.left = 0
            self.vx = 0
        if self.rect.right > W and "E" not in game.room["doors"]:
            self.rect.right = W
            self.vx = 0
        if self.rect.top < 0 and "N" not in game.room["doors"]:
            self.rect.top = 0
            self.vy = 0
        if self.rect.bottom > H + 35 and "S" not in game.room["doors"]:
            self.rect.bottom = H
            self.vy = 0

        # Frappe de mêlée : une seule touche par ennemi et par coup.
        if self.attack_time > 0:
            hitbox = self.attack_rect()
            for enemy in game.enemies:
                if not enemy.dead and enemy.ident not in self.attack_hit and hitbox.colliderect(enemy.rect):
                    enemy.hit(1, game)
                    self.attack_hit.add(enemy.ident)
            if game.boss and not game.boss.dead and hitbox.colliderect(game.boss.rect):
                if "boss" not in self.attack_hit:
                    game.boss.hit(1, game)
                    self.attack_hit.add("boss")
            # Les murs fissurés peuvent être brisés avec une frappe.
            for ident, bx, by, bw, bh in game.room.get("breakables", []):
                wall = pygame.Rect(bx, by, bw, bh)
                if ident not in game.broken and hitbox.colliderect(wall):
                    game.broken.add(ident)
                    game.spawn_particles(wall.centerx, wall.centery, C["gold"], 28)
                    game.toast("Mur secret brisé ! Une relique était cachée derrière.", 2.6)
                    if "relic_secret" not in game.collected:
                        game.pickups.append(Pickup("relic_secret", "relic", 945, 344))
                    game.save()

        # Pièges
        for hazard in game.current_hazards():
            if self.rect.colliderect(hazard):
                self.hurt(1, game)
                if self.health > 0:
                    self.rect.bottom = min(self.rect.bottom, hazard.top - 1)
                    self.vy = -370

        # Animation et position sûre
        if self.on_ground and self.rect.bottom < H - 5:
            self.last_safe = (self.rect.x, self.rect.y)

    def draw(self, surf):
        if self.invuln > 0 and int(self.invuln * 13) % 2 == 0:
            return
        r = self.rect
        bob = math.sin(self.anim * 12) * (2 if abs(self.vx) > 15 and self.on_ground else 0)
        x, y = r.centerx, r.centery + bob
        cloak = (51, 78, 117)
        if self.dash_time > 0:
            glow_circle(surf, (x - self.facing * 20, y), 30, C["cyan"], 65)
        pygame.draw.ellipse(surf, (5, 9, 22), (r.x - 5, r.bottom - 7, r.w + 10, 12))
        pygame.draw.polygon(surf, cloak, [(x - 12, y - 4), (x + 12, y - 4), (x + 18, y + 22),
                                           (x + 3, y + 16), (x - 15, y + 24)])
        pygame.draw.polygon(surf, (100, 143, 181), [(x - 9, y - 10), (x + 9, y - 10), (x + 12, y + 17), (x - 10, y + 18)])
        pygame.draw.circle(surf, (220, 232, 244), (int(x), int(y - 13)), 13)
        pygame.draw.arc(surf, (76, 105, 146), (x - 14, y - 28, 28, 27), math.pi, math.tau, 4)
        eye_x = x + self.facing * 4
        pygame.draw.line(surf, C["cyan"], (eye_x - 4, y - 14), (eye_x + 4, y - 14), 3)
        pygame.draw.line(surf, (21, 38, 63), (x - 7, y + 20), (x - 9, y + 25), 4)
        pygame.draw.line(surf, (21, 38, 63), (x + 6, y + 20), (x + 8, y + 25), 4)
        if self.attack_time > 0:
            hr = self.attack_rect()
            slash = pygame.Surface((hr.w + 30, hr.h + 24), pygame.SRCALPHA)
            pygame.draw.arc(slash, (160, 246, 255, 230), (5, 2, hr.w + 14, hr.h + 18),
                            -1.0 if self.facing > 0 else 2.2, 1.8 if self.facing > 0 else 5.0, 5)
            surf.blit(slash, (hr.x - 10, hr.y - 12))


# -----------------------------------------------------------------------------
# Particules et interface tactile
# -----------------------------------------------------------------------------
class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = float(x), float(y)
        angle = random.random() * math.tau
        speed = random.uniform(45, 220)
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.life = self.max_life = random.uniform(0.25, 0.7)
        self.color = color
        self.size = random.randint(2, 5)

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.97
        self.vy += 110 * dt

    def draw(self, surf):
        if self.life > 0:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), max(1, int(self.size * self.life / self.max_life)))


TOUCH_BUTTONS = {
    "left": pygame.Rect(28, 435, 64, 64),
    "right": pygame.Rect(104, 435, 64, 64),
    "jump": pygame.Rect(820, 430, 68, 68),
    "attack": pygame.Rect(735, 458, 58, 58),
    "dash": pygame.Rect(875, 350, 58, 58),
    "cast": pygame.Rect(800, 350, 58, 58),
}


# -----------------------------------------------------------------------------
# Jeu
# -----------------------------------------------------------------------------
class Game:
    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("L'Abîme de Verre")
        try:
            if IS_ANDROID:
                self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                self.screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
        except pygame.error:
            self.screen = pygame.display.set_mode((W, H))
        self.canvas = pygame.Surface((W, H)).convert()
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "menu"
        self.current_room = "sanctuaire"
        self.room = ROOMS[self.current_room]
        self.player = Player()
        self.enemies: list[Enemy] = []
        self.pickups: list[Pickup] = []
        self.projectiles: list[Projectile] = []
        self.particles: list[Particle] = []
        self.boss: Optional[Boss] = None
        self.shards = 0
        self.relics = 0
        self.collected = set()
        self.killed = set()
        self.broken = set()
        self.discovered = {"sanctuaire"}
        self.boss_defeated = False
        self.defeated_bosses = set()
        self.completed_quests = set()
        self.dialogue_npc = None
        self.dialogue_lines = []
        self.dialogue_index = 0
        self.dialogue_reward_pending = False
        self.story_seen = False
        self.checkpoint = ("sanctuaire", 180, 450)
        self.toast_text = ""
        self.toast_time = 0
        self.lock_message_cd = 0
        self.show_touch = IS_ANDROID
        self.show_map = False
        self.show_inventory = False
        self.hold_mouse = False
        self.mouse_pos = (0, 0)
        self.mobile_pressed = set()
        self.input_prev = {"jump": False, "attack": False, "dash": False, "cast": False}
        self.buttons_menu = []
        self.room_stars = {}
        self.load_room_objects()
        self.has_save = SAVE_PATH.exists()
        self.load_save_preview = None

    def current_platforms(self):
        platforms = [pygame.Rect(0, H - 40, W, 40)]
        # Une ouverture dans le sol permet de tomber dans une porte sud.
        if "S" in self.room["doors"]:
            platforms = [pygame.Rect(0, H - 40, 420, 40), pygame.Rect(540, H - 40, W - 540, 40)]
        platforms.extend(pygame.Rect(*p) for p in self.room.get("platforms", []))
        # Les murs fissurés bloquent le passage tant qu'ils ne sont pas détruits.
        for ident, x, y, w, h in self.room.get("breakables", []):
            if ident not in self.broken:
                platforms.append(pygame.Rect(x, y, w, h))
        # Le sol du boss est déjà segmenté dans sa définition.
        if self.current_room == "coeur":
            platforms = [pygame.Rect(*p) for p in self.room.get("platforms", [])]
        return platforms

    def current_hazards(self):
        return [pygame.Rect(*h) for h in self.room.get("hazards", [])]

    def load_room_objects(self):
        self.room = ROOMS[self.current_room]
        self.enemies = []
        self.pickups = []
        self.projectiles = []
        for kind, x, y, left, right, ident in self.room.get("enemies", []):
            if ident not in self.killed:
                self.enemies.append(Enemy(kind, x, y, left, right, ident))
        for ident, kind, x, y in self.room.get("pickups", []):
            if ident not in self.collected and not (kind in ABILITY_INFO and kind in self.player.abilities):
                self.pickups.append(Pickup(ident, kind, x, y))
        # Si le joueur a déjà ouvert le mur secret puis quitté la salle, la relique reste là.
        if self.current_room == "archives" and "mur_secret" in self.broken and "relic_secret" not in self.collected:
            self.pickups.append(Pickup("relic_secret", "relic", 945, 344))
        boss_marker = self.room.get("boss")
        boss_done = self.boss_defeated if self.current_room == "coeur" else self.current_room in self.defeated_bosses
        self.boss = Boss(self.current_room) if boss_marker and not boss_done else None
        self.discovered.add(self.current_room)
        self.make_room_stars()

    def make_room_stars(self):
        seed = sum(ord(c) for c in self.current_room) * 19
        rng = random.Random(seed)
        self.room_stars[self.current_room] = [(rng.randrange(W), rng.randrange(30, 450), rng.randrange(1, 4), rng.random() * 5)
                                              for _ in range(70)]

    def toast(self, message, duration=2.2):
        self.toast_text = message
        self.toast_time = duration

    def spawn_particles(self, x, y, color, count=10):
        self.particles.extend(Particle(x, y, color) for _ in range(count))

    def save(self):
        data = {
            "room": self.current_room,
            "x": self.player.rect.x, "y": self.player.rect.y,
            "health": self.player.health, "max_health": self.player.max_health,
            "mana": self.player.mana, "abilities": sorted(self.player.abilities),
            "shards": self.shards, "relics": self.relics,
            "collected": sorted(self.collected), "killed": sorted(self.killed),
            "broken": sorted(self.broken), "discovered": sorted(self.discovered),
            "boss_defeated": self.boss_defeated,
            "defeated_bosses": sorted(self.defeated_bosses),
            "completed_quests": sorted(self.completed_quests),
            "story_seen": self.story_seen,
            "checkpoint": list(self.checkpoint),
        }
        try:
            SAVE_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            self.has_save = True
        except OSError:
            self.toast("Impossible d'écrire la sauvegarde.", 2.5)

    def load(self):
        if not SAVE_PATH.exists():
            return False
        try:
            data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
            room = data.get("room", "sanctuaire")
            self.current_room = room if room in ROOMS else "sanctuaire"
            self.player = Player(data.get("x", 170), data.get("y", 450))
            self.player.health = clamp(int(data.get("health", 5)), 1, 8)
            self.player.max_health = clamp(int(data.get("max_health", 5)), 5, 8)
            self.player.mana = clamp(int(data.get("mana", 3)), 0, 4)
            self.player.abilities = set(data.get("abilities", [])) & set(ABILITY_INFO)
            self.shards = max(0, int(data.get("shards", 0)))
            self.relics = max(0, int(data.get("relics", 0)))
            self.collected = set(data.get("collected", []))
            self.killed = set(data.get("killed", []))
            self.broken = set(data.get("broken", []))
            self.discovered = set(data.get("discovered", ["sanctuaire"]))
            self.discovered.add(self.current_room)
            self.boss_defeated = bool(data.get("boss_defeated", False))
            self.defeated_bosses = set(data.get("defeated_bosses", []))
            self.completed_quests = set(data.get("completed_quests", []))
            self.story_seen = bool(data.get("story_seen", True))
            cp = data.get("checkpoint", ["sanctuaire", 180, 450])
            if isinstance(cp, list) and len(cp) == 3 and cp[0] in ROOMS:
                self.checkpoint = tuple(cp)
            self.load_room_objects()
            self.toast("Sauvegarde chargée.", 1.8)
            return True
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            self.toast("Sauvegarde illisible : nouvelle partie disponible.", 2.8)
            return False

    def new_game(self):
        self.current_room = "sanctuaire"
        self.player = Player(170, 450)
        self.shards = self.relics = 0
        self.collected = set()
        self.killed = set()
        self.broken = set()
        self.discovered = {"sanctuaire"}
        self.boss_defeated = False
        self.defeated_bosses = set()
        self.completed_quests = set()
        self.story_seen = False
        self.dialogue_npc = None
        self.checkpoint = ("sanctuaire", 180, 450)
        self.load_room_objects()
        self.state = "prologue"
        self.save()

    def respawn(self):
        self.player.health = self.player.max_health
        self.player.mana = self.player.max_mana
        room, x, y = self.checkpoint
        self.current_room = room
        self.load_room_objects()
        self.player.rect.topleft = (x, y)
        self.player.vx = self.player.vy = 0
        self.player.invuln = 1.5
        self.toast("Tu reprends ton souffle au dernier autel.", 2.4)
        self.save()

    def transition(self, direction):
        target, requirement = self.room["doors"][direction]
        if requirement and requirement not in self.player.abilities:
            if self.lock_message_cd <= 0:
                label = ABILITY_INFO[requirement][0]
                self.toast(f"Scellé · capacité requise : {label}", 2.0)
                self.lock_message_cd = 1.2
            # Remet le personnage à l'intérieur de la pièce.
            if direction == "E": self.player.rect.right = W - 2
            elif direction == "W": self.player.rect.left = 2
            elif direction == "N":
                self.player.rect.top = 2
                self.player.vy = 0
            else:
                self.player.rect.bottom = H - 42
                self.player.vy = 0
            return
        old = direction
        self.current_room = target
        self.load_room_objects()
        if old == "E":
            self.player.rect.left = 24
            self.player.rect.centery = clamp(self.player.rect.centery, 90, 420)
        elif old == "W":
            self.player.rect.right = W - 24
            self.player.rect.centery = clamp(self.player.rect.centery, 90, 420)
        elif old == "N":
            self.player.rect.bottom = H - 55
            # Évite de réentrer immédiatement par une porte sud située au milieu du sol.
            self.player.rect.centerx = 625
        elif old == "S":
            self.player.rect.top = 75
            self.player.rect.centerx = W // 2
        self.player.vx = self.player.vy = 0
        self.player.invuln = 0.5
        self.save()
        self.toast(self.room["name"], 1.6)

    def check_doors(self):
        if self.player.rect.right < 0 and "W" in self.room["doors"]:
            self.transition("W")
        elif self.player.rect.left > W and "E" in self.room["doors"]:
            self.transition("E")
        elif self.player.rect.bottom < 0 and "N" in self.room["doors"]:
            self.transition("N")
        elif self.player.rect.top > H and "S" in self.room["doors"]:
            self.transition("S")

    def collect_pickups(self):
        for pickup in self.pickups[:]:
            if self.player.rect.colliderect(pickup.rect):
                self.collected.add(pickup.ident)
                if pickup.kind == "shard":
                    self.shards += 1
                    self.toast("Éclat de verre récupéré.", 1.2)
                    col = C["cyan"]
                elif pickup.kind == "relic":
                    self.relics += 1
                    self.toast("Relique ancienne découverte !", 2.0)
                    col = C["gold"]
                elif pickup.kind == "heart":
                    self.player.max_health = min(8, self.player.max_health + 1)
                    self.player.health = self.player.max_health
                    self.toast("Cœur ancien : santé maximale augmentée !", 2.0)
                    col = C["red"]
                else:
                    self.player.abilities.add(pickup.kind)
                    title, desc, col = ABILITY_INFO[pickup.kind]
                    self.state = "ability"
                    self.ability_unlocked = pickup.kind
                    self.ability_timer = 0
                    self.toast(f"Capacité obtenue : {title}", 2.2)
                self.spawn_particles(pickup.x, pickup.y, col, 22)
                self.pickups.remove(pickup)
                self.save()

    def quest_progress(self, quest_id):
        if quest_id == "q_shards":
            return self.shards
        if quest_id == "q_relics":
            return self.relics
        if quest_id == "q_hunters":
            return len(self.killed)
        return 0

    def start_npc_dialogue(self, room_id, npc):
        quest_id = npc["quest"]
        self.dialogue_npc = (room_id, npc)
        if quest_id in self.completed_quests:
            lines = ["Merci encore. Grâce à toi, ces profondeurs ont changé.", "Continue ton exploration : d'autres secrets attendent."]
            self.dialogue_reward_pending = False
        elif self.quest_progress(quest_id) >= npc["need"]:
            lines = npc["done"]
            self.dialogue_reward_pending = True
        else:
            progress = self.quest_progress(quest_id)
            lines = npc["intro"] + [f"Progression : {progress}/{npc['need']}. Reviens me voir quand tu auras terminé."]
            self.dialogue_reward_pending = False
        self.dialogue_lines = lines
        self.dialogue_index = 0
        self.state = "dialogue"

    def finish_npc_dialogue(self):
        if self.dialogue_reward_pending and self.dialogue_npc:
            room_id, npc = self.dialogue_npc
            quest_id = npc["quest"]
            if quest_id not in self.completed_quests:
                self.completed_quests.add(quest_id)
                if quest_id == "q_shards":
                    self.player.max_health = min(8, self.player.max_health + 1)
                    self.player.health = self.player.max_health
                    self.toast("Quête terminée : +1 santé maximale !", 3)
                elif quest_id == "q_relics":
                    self.shards += 12
                    self.player.mana = self.player.max_mana
                    self.toast("Quête terminée : 12 éclats et énergie restaurée !", 3)
                elif quest_id == "q_hunters":
                    self.player.max_health = min(8, self.player.max_health + 1)
                    self.player.health = self.player.max_health
                    self.toast("Quête terminée : +1 santé maximale !", 3)
                self.save()
        self.dialogue_npc = None
        self.dialogue_lines = []
        self.dialogue_reward_pending = False
        self.state = "playing"

    def interact(self):
        npc = NPCS.get(self.current_room)
        if npc and math.dist(self.player.rect.center, (npc["x"], npc["y"] - 12)) < 105:
            self.start_npc_dialogue(self.current_room, npc)
            return
        shrine = self.room.get("shrine")
        if shrine and math.dist(self.player.rect.center, shrine) < 85:
            self.player.health = self.player.max_health
            self.player.mana = self.player.max_mana
            self.checkpoint = (self.current_room, self.player.rect.x, self.player.rect.y)
            self.save()
            self.toast("Autel activé · santé et énergie restaurées.", 2.3)
            self.spawn_particles(*shrine, C["cyan"], 18)
        else:
            self.toast("Rien à activer ici.", 1.1)

    def update_projectiles(self, dt):
        for p in self.projectiles[:]:
            p.update(dt)
            remove = p.life <= 0 or p.x < -40 or p.x > W + 40 or p.y < -40 or p.y > H + 40
            if not remove:
                for platform in self.current_platforms():
                    if p.rect.colliderect(platform):
                        remove = True
                        break
            if not remove and p.friendly:
                for enemy in self.enemies:
                    if not enemy.dead and p.rect.colliderect(enemy.rect):
                        enemy.hit(p.damage, self)
                        remove = True
                        break
                if not remove and self.boss and not self.boss.dead and p.rect.colliderect(self.boss.rect):
                    self.boss.hit(p.damage, self)
                    remove = True
            elif not remove and not p.friendly and p.rect.colliderect(self.player.rect):
                self.player.hurt(p.damage, self)
                remove = True
            if remove and p in self.projectiles:
                self.projectiles.remove(p)

    def update(self, dt, inp):
        if self.state == "prologue":
            if inp["start_pressed"] or inp["interact_pressed"] or inp["jump_pressed"]:
                self.story_seen = True
                self.state = "playing"
                self.save()
        elif self.state == "dialogue":
            if inp["interact_pressed"] or inp["attack_pressed"] or inp["jump_pressed"]:
                self.dialogue_index += 1
                if self.dialogue_index >= len(self.dialogue_lines):
                    self.finish_npc_dialogue()
        elif self.state == "playing":
            self.lock_message_cd = max(0, self.lock_message_cd - dt)
            self.toast_time = max(0, self.toast_time - dt)
            self.player.update(dt, self, inp)
            self.check_doors()
            self.collect_pickups()
            if inp["interact_pressed"]:
                self.interact()
            for e in self.enemies:
                e.update(dt, self)
            if self.boss:
                self.boss.update(dt, self)
            self.update_projectiles(dt)
            for p in self.pickups:
                p.update(dt)
            for particle in self.particles:
                particle.update(dt)
            self.particles = [p for p in self.particles if p.life > 0]
            if inp["map_pressed"]:
                self.state = "map"
            elif inp["inventory_pressed"]:
                self.state = "inventory"
            elif inp["pause_pressed"]:
                self.state = "pause"
        elif self.state == "ability":
            self.ability_timer += dt
            if inp["jump_pressed"] or inp["attack_pressed"] or inp["pause_pressed"] or self.ability_timer > 4.5:
                self.state = "playing"
        elif self.state in ("map", "inventory", "pause", "victory"):
            if self.state == "victory" and inp["start_pressed"]:
                self.state = "playing"
            elif inp["pause_pressed"] or inp["map_pressed"] or inp["inventory_pressed"]:
                if self.state != "victory":
                    self.state = "playing"
        elif self.state == "menu":
            if inp["start_pressed"]:
                if self.has_save:
                    self.load()
                    self.state = "playing"
                else:
                    self.new_game()

    # ------------------------------------------------------------------
    # Dessin du monde
    # ------------------------------------------------------------------
    def draw_background(self, surf):
        top, bottom, accent = THEMES[self.room["theme"]]
        for y in range(0, H, 4):
            t = y / H
            col = tuple(int(lerp(top[i], bottom[i], t)) for i in range(3))
            pygame.draw.rect(surf, col, (0, y, W, 4))
        # Grandes silhouettes de cristaux au fond.
        seed = sum(ord(c) for c in self.current_room) * 13
        rng = random.Random(seed)
        for i in range(13):
            x = i * 84 - 25 + rng.randint(-20, 20)
            base = 440 + rng.randint(-30, 30)
            height = rng.randint(85, 210)
            width = rng.randint(20, 55)
            poly = [(x, base), (x + width * .35, base - height * .72), (x + width * .52, base - height),
                    (x + width * .68, base - height * .45), (x + width, base)]
            pygame.draw.polygon(surf, tuple(int(v * .55) for v in bottom), poly)
            pygame.draw.line(surf, (*accent,), (x + width * .52, base - height + 12), (x + width * .55, base - 8), 1)
        # Étoiles lentes.
        for sx, sy, size, phase in self.room_stars.get(self.current_room, []):
            bright = 0.45 + 0.35 * math.sin(pygame.time.get_ticks() * .001 + phase)
            col = tuple(int(v * bright) for v in accent)
            pygame.draw.circle(surf, col, (sx, sy), size)

    def draw_platform(self, surf, rect):
        _, _, accent = THEMES[self.room["theme"]]
        pygame.draw.rect(surf, (8, 12, 28), rect.move(0, 7), border_radius=5)
        pygame.draw.rect(surf, (35, 48, 72), rect, border_radius=5)
        pygame.draw.rect(surf, accent, (rect.x, rect.y, rect.w, 4), border_radius=2)
        for x in range(rect.x + 12, rect.right - 8, 28):
            pygame.draw.line(surf, (65, 79, 107), (x, rect.y + 8), (x + 5, rect.bottom - 3), 1)

    def draw_doors(self, surf):
        for direction, (target, req) in self.room["doors"].items():
            locked = req and req not in self.player.abilities
            col = (105, 94, 130) if locked else C["cyan"]
            if direction == "E": rect = pygame.Rect(W - 12, 205, 12, 130)
            elif direction == "W": rect = pygame.Rect(0, 205, 12, 130)
            elif direction == "N": rect = pygame.Rect(420, 0, 120, 12)
            else: rect = pygame.Rect(420, H - 12, 120, 12)
            glow_circle(surf, rect.center, 24, col, 28)
            pygame.draw.rect(surf, col, rect, border_radius=5)
            if locked:
                text(surf, "×", rect.center, 21, C["white"], True, True)

    def draw_world(self, surf):
        self.draw_background(surf)
        # Brume légère au premier plan.
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.ellipse(veil, (130, 185, 220, 12), (-120, 380, 650, 150))
        pygame.draw.ellipse(veil, (180, 115, 210, 10), (530, 400, 650, 160))
        surf.blit(veil, (0, 0))
        for platform in self.current_platforms():
            self.draw_platform(surf, platform)
        for hazard in self.current_hazards():
            pygame.draw.rect(surf, (53, 24, 50), hazard, border_radius=5)
            for x in range(hazard.x, hazard.right, 18):
                pygame.draw.polygon(surf, C["red"], [(x, hazard.y + 5), (x + 9, hazard.y - 8), (x + 18, hazard.y + 5)])
        # Autel
        shrine = self.room.get("shrine")
        if shrine:
            x, y = shrine
            glow_circle(surf, (x, y - 22), 35, C["cyan"], 42)
            pygame.draw.polygon(surf, (55, 108, 134), [(x - 23, y), (x - 14, y - 35), (x, y - 46),
                                                       (x + 14, y - 35), (x + 23, y)])
            pygame.draw.polygon(surf, C["cyan"], [(x, y - 38), (x + 8, y - 22), (x, y - 8), (x - 8, y - 22)])
            text(surf, "E", (x, y - 62), 13, C["white"], True, True)
        for ident, x, y, w, h in self.room.get("breakables", []):
            if ident not in self.broken:
                r = pygame.Rect(x, y, w, h)
                pygame.draw.rect(surf, (37, 47, 73), r, border_radius=4)
                pygame.draw.rect(surf, (108, 140, 180), r, 2, border_radius=4)
                pygame.draw.line(surf, (160, 192, 217), (x + 8, y + 10), (x + w - 8, y + h - 12), 2)
                pygame.draw.line(surf, (160, 192, 217), (x + w - 10, y + 8), (x + 13, y + h - 15), 1)
        npc = NPCS.get(self.current_room)
        if npc:
            nx, ny = npc["x"], npc["y"]
            glow_circle(surf, (nx, ny - 28), 34, C["gold"], 35)
            pygame.draw.ellipse(surf, (35, 39, 62), (nx - 15, ny - 32, 30, 34))
            pygame.draw.circle(surf, (222, 190, 151), (nx, ny - 45), 12)
            pygame.draw.polygon(surf, (104, 153, 185), [(nx - 15, ny - 30), (nx + 15, ny - 30), (nx + 20, ny), (nx - 20, ny)])
            pygame.draw.circle(surf, C["gold"], (nx, ny - 45), 12, 2)
            text(surf, npc["name"], (nx, ny - 73), 12, C["gold"], True, True)
            if math.dist(self.player.rect.center, (nx, ny - 12)) < 105:
                text(surf, "E · PARLER", (nx, ny - 91), 11, C["white"], True, True)
        self.draw_doors(surf)
        for pickup in self.pickups:
            pickup.draw(surf)
        for enemy in self.enemies:
            enemy.draw(surf)
        if self.boss:
            self.boss.draw(surf)
        for p in self.projectiles:
            p.draw(surf)
        self.player.draw(surf)
        for p in self.particles:
            p.draw(surf)
        self.draw_hud(surf)
        self.draw_touch_controls(surf)
        if self.toast_time > 0 and self.toast_text:
            rect = pygame.Rect(190, 66, 580, 42)
            draw_panel(surf, rect, (8, 13, 28, 210), (116, 177, 208, 110), 12)
            text(surf, self.toast_text, rect.center, 16, C["white"], True, True)

    def draw_hud(self, surf):
        # Santé
        for i in range(self.player.max_health):
            draw_heart(surf, 28 + i * 25, 29, i < self.player.health, .9)
        # Énergie
        text(surf, "ÉNERGIE", (18, 48), 10, C["muted"], True)
        for i in range(self.player.max_mana):
            pygame.draw.circle(surf, C["violet"] if i < self.player.mana else (54, 54, 79), (88 + i * 17, 54), 5)
            pygame.draw.circle(surf, (225, 210, 255), (88 + i * 17, 54), 5, 1)
        # Nom de salle
        text_right(surf, self.room["name"], W - 18, 18, 18, C["white"], True)
        # Monnaie / reliques
        text_right(surf, f"◇ {self.shards}    ✧ {self.relics}/16", W - 18, 43, 13, C["gold"])
        # Capacités rapides
        x = 18
        for ability, key in (("DASH", "⇢"), ("DOUBLE", "Ⅱ"), ("BOLT", "✦")):
            col = ABILITY_INFO[ability][2] if ability in self.player.abilities else (63, 70, 91)
            pygame.draw.circle(surf, (20, 27, 48), (x + 13, H - 25), 15)
            pygame.draw.circle(surf, col, (x + 13, H - 25), 15, 2)
            text(surf, key, (x + 13, H - 25), 13, col, True, True)
            x += 42
        text(surf, f"Quêtes : {len(self.completed_quests)}/3", (W // 2, 34), 11, C["gold"], True, True)
        text(surf, "M : carte   I : reliques   Échap : pause", (W // 2, 17), 11, (169, 185, 207), False, True)
        if self.boss:
            bar = pygame.Rect(330, 78, 300, 12)
            pygame.draw.rect(surf, (25, 15, 33), bar, border_radius=6)
            inner = pygame.Rect(bar.x + 2, bar.y + 2, int((bar.w - 4) * self.boss.hp / self.boss.max_hp), bar.h - 4)
            pygame.draw.rect(surf, C["red"], inner, border_radius=5)
            text(surf, self.boss.names.get(self.boss.ident, "GARDIEN"), (W // 2, 62), 12, C["white"], True, True)

    def draw_touch_controls(self, surf):
        if not self.show_touch or self.state != "playing":
            return
        labels = {"left": "◀", "right": "▶", "jump": "SAUT", "attack": "⚔", "dash": "DASH", "cast": "✦"}
        for name, rect in TOUCH_BUTTONS.items():
            active = name in self.mobile_pressed
            col = (110, 220, 235, 115 if active else 54)
            layer = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            pygame.draw.ellipse(layer, (10, 20, 39, 100 if active else 65), layer.get_rect())
            pygame.draw.ellipse(layer, col, layer.get_rect(), 2)
            surf.blit(layer, rect.topleft)
            text(surf, labels[name], rect.center, 13 if name in ("jump", "dash", "cast") else 22,
                 (210, 245, 255), True, True)

    def draw_map(self, surf):
        self.draw_world(surf)
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((3, 6, 18, 190))
        surf.blit(overlay, (0, 0))
        panel = pygame.Rect(115, 55, 730, 430)
        draw_panel(surf, panel, (8, 13, 29, 240), (109, 177, 206, 170), 18)
        text(surf, "CARTE DES PROFONDEURS", (W // 2, 88), 27, C["white"], True, True)
        text(surf, "Les salles découvertes apparaissent en lumière.", (W // 2, 117), 13, C["muted"], False, True)
        cell_w, cell_h = 132, 72
        center = (W // 2, 300)
        coords = [ROOMS[r]["coord"] for r in self.discovered if r in ROOMS]
        if coords:
            minx, maxx = min(c[0] for c in coords), max(c[0] for c in coords)
            miny, maxy = min(c[1] for c in coords), max(c[1] for c in coords)
        else:
            minx = maxx = miny = maxy = 0
        scale = min(1, 500 / max(1, (maxx - minx + 1) * cell_w), 245 / max(1, (maxy - miny + 1) * cell_h))
        map_centers = {}
        map_rects = {}
        for room_id in self.discovered:
            if room_id not in ROOMS:
                continue
            rx, ry = ROOMS[room_id]["coord"]
            x = center[0] + (rx - (minx + maxx) / 2) * cell_w * scale
            y = center[1] + (ry - (miny + maxy) / 2) * cell_h * scale
            rect = pygame.Rect(0, 0, int(90 * scale + 30), int(46 * scale + 22))
            rect.center = (int(x), int(y))
            map_centers[room_id] = rect.center
            map_rects[room_id] = rect
        for room_id, pos in map_centers.items():
            rx, ry = ROOMS[room_id]["coord"]
            for other, other_pos in map_centers.items():
                ox, oy = ROOMS[other]["coord"]
                if abs(rx - ox) + abs(ry - oy) == 1 and room_id < other:
                    pygame.draw.line(surf, (69, 117, 151), pos, other_pos, 4)
        for room_id, rect in map_rects.items():
            is_here = room_id == self.current_room
            col = C["cyan"] if is_here else (93, 135, 177)
            pygame.draw.rect(surf, (20, 42, 65), rect, border_radius=7)
            pygame.draw.rect(surf, col, rect, 3 if is_here else 1, border_radius=7)
            text(surf, ROOMS[room_id]["name"].replace("Le ", "").replace("Les ", "")[:16], rect.center,
                 max(9, int(12 * scale + 2)), C["white"] if is_here else C["muted"], is_here, True)
        text(surf, "M / Échap pour revenir", (W // 2, 451), 13, C["muted"], False, True)

    def draw_inventory(self, surf):
        self.draw_world(surf)
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((3, 6, 18, 205))
        surf.blit(overlay, (0, 0))
        panel = pygame.Rect(150, 52, 660, 440)
        draw_panel(surf, panel, (9, 15, 32, 245), (142, 127, 196, 170), 18)
        text(surf, "CARNET DU VOYAGEUR", (W // 2, 88), 27, C["white"], True, True)
        y = 145
        for key, (title_, desc, col) in ABILITY_INFO.items():
            unlocked = key in self.player.abilities
            pygame.draw.circle(surf, col if unlocked else (57, 64, 85), (215, y + 13), 17, 3)
            text(surf, "✦" if key == "BOLT" else ("Ⅱ" if key == "DOUBLE" else "➜"), (215, y + 13), 16,
                 col if unlocked else (80, 86, 105), True, True)
            text(surf, title_ if unlocked else "Pouvoir inconnu", (250, y), 18,
                 C["white"] if unlocked else C["muted"], True)
            text(surf, desc if unlocked else "Cette capacité n'a pas encore été découverte.", (250, y + 25), 13, C["muted"])
            y += 75
        pygame.draw.line(surf, (65, 83, 113), (190, 382), (770, 382), 1)
        text(surf, f"Éclats : {self.shards}     Reliques : {self.relics}/16     Salles explorées : {len(self.discovered)}/{len(ROOMS)}",
             (W // 2, 415), 15, C["gold"], True, True)
        text(surf, "I / Échap pour revenir", (W // 2, 463), 13, C["muted"], False, True)

    def draw_ability_screen(self, surf):
        self.draw_world(surf)
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((3, 5, 17, 205))
        surf.blit(overlay, (0, 0))
        ability = self.ability_unlocked
        title_, desc, col = ABILITY_INFO[ability]
        glow_circle(surf, (W // 2, 190), 75, col, 90)
        pygame.draw.polygon(surf, col, [(480, 125), (530, 190), (480, 255), (430, 190)])
        pygame.draw.polygon(surf, C["white"], [(480, 150), (510, 190), (480, 230), (450, 190)], 2)
        text(surf, "NOUVELLE CAPACITÉ", (W // 2, 300), 15, col, True, True)
        text(surf, title_, (W // 2, 340), 32, C["white"], True, True)
        text(surf, desc, (W // 2, 380), 16, C["muted"], False, True)
        text(surf, "Appuie sur SAUT ou ATTAQUE pour continuer", (W // 2, 455), 13, C["white"], False, True)

    def draw_dialogue(self, surf):
        self.draw_world(surf)
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((2, 5, 18, 125))
        surf.blit(shade, (0, 0))
        panel = pygame.Rect(105, 355, 750, 145)
        draw_panel(surf, panel, (8, 15, 32, 245), (225, 190, 119, 190), 16)
        if self.dialogue_npc:
            text(surf, self.dialogue_npc[1]["name"], (panel.x + 24, panel.y + 18), 17, C["gold"], True)
        line = self.dialogue_lines[self.dialogue_index] if self.dialogue_lines else "..."
        text(surf, line, (panel.x + 24, panel.y + 58), 17, C["white"])
        text(surf, "E / SAUT / ATTAQUE · continuer", (panel.right - 22, panel.bottom - 27), 11, C["muted"], False)

    def draw_prologue(self, surf):
        self.draw_world(surf)
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((3, 5, 20, 215))
        surf.blit(shade, (0, 0))
        glow_circle(surf, (W // 2, 145), 95, C["cyan"], 55)
        text(surf, "AVANT LA FRACTURE", (W // 2, 205), 16, C["cyan"], True, True)
        text(surf, "Le Prisme maintenait les six royaumes en équilibre.", (W // 2, 270), 19, C["white"], False, True)
        text(surf, "Puis une voix venue des profondeurs l'a brisé.", (W // 2, 307), 19, C["white"], False, True)
        text(surf, "Tu t'éveilles seul dans le Sanctuaire noyé.", (W // 2, 344), 19, C["white"], False, True)
        text(surf, "Retrouve les pouvoirs perdus. Réunis les reliques. Découvre la vérité.", (W // 2, 405), 14, C["gold"], False, True)
        text(surf, "ENTRÉE / TOUCHER POUR COMMENCER", (W // 2, 465), 14, C["white"], True, True)

    def draw_menu(self, surf):
        # Écran titre avec décor animé.
        old_room = self.current_room
        self.current_room = "sanctuaire"
        self.room = ROOMS[self.current_room]
        self.draw_background(surf)
        self.current_room = old_room
        self.room = ROOMS[old_room]
        for i in range(9):
            x = 90 + i * 100
            h = 90 + int(55 * math.sin(pygame.time.get_ticks() * .001 + i))
            pygame.draw.polygon(surf, (28, 65, 89), [(x, 440), (x + 27, 440 - h), (x + 46, 440)])
        glow_circle(surf, (W // 2, 165), 105, C["cyan"], 45)
        pygame.draw.polygon(surf, (95, 210, 220), [(480, 75), (545, 160), (480, 245), (415, 160)])
        pygame.draw.polygon(surf, (220, 255, 255), [(480, 105), (520, 160), (480, 215), (440, 160)], 2)
        text(surf, "L'ABÎME", (W // 2, 278), 48, C["white"], True, True)
        text(surf, "DE VERRE", (W // 2, 326), 31, C["cyan"], True, True)
        text(surf, "Un metroidvania d'exploration, de lumière et de mystère", (W // 2, 367), 14, C["muted"], False, True)
        new_rect = pygame.Rect(335, 410, 290, 42)
        draw_panel(surf, new_rect, (16, 36, 56, 235), (98, 216, 226, 180), 11)
        text(surf, "CONTINUER" if self.has_save else "NOUVELLE PARTIE", new_rect.center, 17, C["white"], True, True)
        text(surf, "Entrée / clic pour jouer", (W // 2, 478), 13, C["muted"], False, True)
        text(surf, "ZQSD / flèches · Espace : saut · J : attaque · Maj : dash · F : magie · E : parler",
             (W // 2, 515), 11, (164, 181, 202), False, True)
        self.buttons_menu = [(new_rect, "start")]

    def draw_pause(self, surf):
        self.draw_world(surf)
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((3, 5, 18, 190))
        surf.blit(overlay, (0, 0))
        panel = pygame.Rect(315, 135, 330, 270)
        draw_panel(surf, panel, (9, 16, 35, 245), (115, 180, 205, 180), 18)
        text(surf, "PAUSE", (W // 2, 180), 30, C["white"], True, True)
        text(surf, "Échap : reprendre", (W // 2, 250), 16, C["cyan"], False, True)
        text(surf, "M : carte    I : carnet", (W // 2, 285), 15, C["muted"], False, True)
        text(surf, "La progression est sauvegardée aux autels.", (W // 2, 350), 12, C["muted"], False, True)

    def draw_victory(self, surf):
        self.draw_world(surf)
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((5, 5, 20, 215))
        surf.blit(overlay, (0, 0))
        glow_circle(surf, (W // 2, 160), 100, C["gold"], 75)
        text(surf, "LE PRISME EST LIBÉRÉ", (W // 2, 250), 33, C["gold"], True, True)
        text(surf, "La lumière revient dans les profondeurs.", (W // 2, 300), 18, C["white"], False, True)
        text(surf, f"Reliques trouvées : {self.relics}/16  ·  Salles explorées : {len(self.discovered)}/{len(ROOMS)}",
             (W // 2, 350), 15, C["muted"], False, True)
        text(surf, "Entrée / Échap : continuer à explorer", (W // 2, 435), 14, C["white"], False, True)

    def draw(self):
        if self.state == "menu":
            self.draw_menu(self.canvas)
        elif self.state == "playing":
            self.draw_world(self.canvas)
        elif self.state == "dialogue":
            self.draw_dialogue(self.canvas)
        elif self.state == "prologue":
            self.draw_prologue(self.canvas)
        elif self.state == "map":
            self.draw_map(self.canvas)
        elif self.state == "inventory":
            self.draw_inventory(self.canvas)
        elif self.state == "pause":
            self.draw_pause(self.canvas)
        elif self.state == "ability":
            self.draw_ability_screen(self.canvas)
        elif self.state == "victory":
            self.draw_victory(self.canvas)
        # Mise à l'échelle avec bandes noires si nécessaire.
        sw, sh = self.screen.get_size()
        scale = min(sw / W, sh / H)
        rw, rh = int(W * scale), int(H * scale)
        scaled = pygame.transform.smoothscale(self.canvas, (rw, rh))
        self.screen.fill((2, 4, 12))
        self.screen.blit(scaled, ((sw - rw) // 2, (sh - rh) // 2))
        pygame.display.flip()

    def to_canvas_pos(self, pos):
        sw, sh = self.screen.get_size()
        scale = min(sw / W, sh / H)
        rw, rh = int(W * scale), int(H * scale)
        ox, oy = (sw - rw) // 2, (sh - rh) // 2
        return ((pos[0] - ox) / scale, (pos[1] - oy) / scale)

    def handle_click(self, pos):
        p = self.to_canvas_pos(pos)
        if self.state == "menu":
            for rect, action in self.buttons_menu:
                if rect.collidepoint(p):
                    if self.has_save and SAVE_PATH.exists():
                        self.load()
                        self.state = "playing"
                    else:
                        self.new_game()
                    return
        if self.state == "victory":
            self.state = "playing"

    def handle_events(self):
        jump = attack = dash = cast = interact = pause = map_key = inv_key = start = False
        axis = 0
        keys = pygame.key.get_pressed()
        left = keys[pygame.K_LEFT] or keys[pygame.K_q] or keys[pygame.K_a]
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        if left and not right: axis = -1
        elif right and not left: axis = 1
        jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_z] or keys[pygame.K_w]
        attack = keys[pygame.K_j] or keys[pygame.K_c]
        dash = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_x]
        cast = keys[pygame.K_f] or keys[pygame.K_o]
        # Boutons tactiles maintenus
        if "left" in self.mobile_pressed: axis -= 1
        if "right" in self.mobile_pressed: axis += 1
        axis = clamp(axis, -1, 1)
        jump = jump or "jump" in self.mobile_pressed
        attack = attack or "attack" in self.mobile_pressed
        dash = dash or "dash" in self.mobile_pressed
        cast = cast or "cast" in self.mobile_pressed
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self.screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE,): pause = True
                if event.key == pygame.K_m: map_key = True
                if event.key == pygame.K_i: inv_key = True
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER): start = True
                if event.key == pygame.K_e: interact = True
                if event.key == pygame.K_h: self.show_touch = not self.show_touch
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                p = self.to_canvas_pos(event.pos)
                if self.state == "menu" or self.state == "victory":
                    self.handle_click(event.pos)
                elif self.state == "playing":
                    for name, rect in TOUCH_BUTTONS.items():
                        if rect.collidepoint(p):
                            self.mobile_pressed.add(name)
                self.hold_mouse = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.mobile_pressed.clear()
                self.hold_mouse = False
            elif event.type == pygame.FINGERDOWN:
                p = (event.x * self.screen.get_width(), event.y * self.screen.get_height())
                cp = self.to_canvas_pos(p)
                if self.state in ("menu", "victory"):
                    self.handle_click(p)
                for name, rect in TOUCH_BUTTONS.items():
                    if rect.collidepoint(cp): self.mobile_pressed.add(name)
            elif event.type == pygame.FINGERUP:
                self.mobile_pressed.clear()
        # Relâchement des boutons tactiles sur Android : l'état est suivi via mouse/finger events.
        jump_pressed = jump and not self.input_prev["jump"]
        attack_pressed = attack and not self.input_prev["attack"]
        dash_pressed = dash and not self.input_prev["dash"]
        cast_pressed = cast and not self.input_prev["cast"]
        self.input_prev.update({"jump": jump, "attack": attack, "dash": dash, "cast": cast})
        return {
            "axis": axis, "jump_pressed": jump_pressed, "attack_pressed": attack_pressed,
            "dash_pressed": dash_pressed, "cast_pressed": cast_pressed,
            "interact_pressed": interact, "pause_pressed": pause,
            "map_pressed": map_key, "inventory_pressed": inv_key,
            "start_pressed": start,
        }

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.035)
            inp = self.handle_events()
            self.update(dt, inp)
            self.draw()
        pygame.quit()


def main():
    try:
        Game().run()
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        print(f"Impossible de démarrer L'Abîme de Verre : {error}", file=sys.stderr)
        raise
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
