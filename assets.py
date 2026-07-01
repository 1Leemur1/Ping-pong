import pygame
import math
import random
PALETTE = {
    "bg":          (8,   10,  24),
    "bg_mid":      (12,  16,  40),
    "neon_green":  (0,   255, 128),
    "neon_blue":   (0,   180, 255),
    "ball":        (255, 220,  50),
    "ball_glow":   (255, 180,   0),
    "text_main":   (220, 220, 255),
    "text_dim":    (80,   80, 140),
    "net":         (40,   40,  90),
    "particle":    (255, 255, 255),
    "white":       (255, 255, 255),
    "black":       (0,     0,   0),
    "red":         (255,  60,  60),
    "gold":        (255, 200,  40),
}
def make_paddle_surface(width: int, height: int, color: tuple) -> pygame.Surface:
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    r, g, b = color
    glow_layers = [
        (6, 20),
        (4, 40),
        (2, 70),
        (1, 110),
    ]
    for margin, alpha in glow_layers:
        glow_surf = pygame.Surface((width + margin * 2, height + margin * 2), pygame.SRCALPHA)
        pygame.draw.rect(
            glow_surf,
            (r, g, b, alpha),
            glow_surf.get_rect(),
            border_radius=4
        )
        surf.blit(glow_surf, (-margin, -margin))
    body_color = (min(r + 20, 255), min(g + 20, 255), min(b + 20, 255), 240)
    pygame.draw.rect(surf, body_color, (0, 0, width, height), border_radius=3)
    seg_count = 6
    seg_h = height // seg_count
    for i in range(1, seg_count):
        y = i * seg_h
        seg_color = (max(r - 60, 0), max(g - 60, 0), max(b - 60, 0), 180)
        pygame.draw.line(surf, seg_color, (2, y), (width - 2, y), 1)
    highlight = (min(r + 80, 255), min(g + 80, 255), min(b + 80, 255), 160)
    pygame.draw.rect(surf, highlight, (1, 2, 2, height - 4), border_radius=1)
    border_color = (min(r + 100, 255), min(g + 100, 255), min(b + 100, 255), 220)
    pygame.draw.rect(surf, border_color, (0, 0, width, height), 2, border_radius=3)
    return surf
def make_ball_surface(radius: int) -> pygame.Surface:
    size = radius * 2 + 20
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy = size // 2, size // 2
    for r in range(radius + 10, radius, -1):
        alpha = int(80 * (1 - (r - radius) / 10))
        pygame.draw.circle(surf, (*PALETTE["ball_glow"], alpha), (cx, cy), r)
    pygame.draw.circle(surf, PALETTE["ball"], (cx, cy), radius)
    pygame.draw.circle(surf, PALETTE["white"], (cx - radius // 4, cy - radius // 4),
                       max(radius // 3, 2))
    pygame.draw.circle(surf, (200, 160, 0), (cx, cy), radius, 1)
    return surf
def make_background(width: int, height: int) -> pygame.Surface:
    surf = pygame.Surface((width, height))
    surf.fill(PALETTE["bg"])
    grid_color = (15, 18, 45)
    for x in range(0, width, 40):
        pygame.draw.line(surf, grid_color, (x, 0), (x, height))
    for y in range(0, height, 40):
        pygame.draw.line(surf, grid_color, (0, y), (width, y))
    rng = random.Random(42)
    for _ in range(120):
        sx = rng.randint(0, width)
        sy = rng.randint(0, height)
        brightness = rng.randint(40, 120)
        star_color = (brightness, brightness, min(brightness + 40, 255))
        size = rng.choice([1, 1, 1, 2])
        pygame.draw.rect(surf, star_color, (sx, sy, size, size))
    cx = width // 2
    dash_h, gap_h = 18, 10
    y = 0
    while y < height:
        pygame.draw.rect(surf, PALETTE["net"], (cx - 2, y, 4, dash_h))
        y += dash_h + gap_h
    for i in range(30):
        alpha = int(80 * (1 - i / 30))
        v_surf = pygame.Surface((1, height), pygame.SRCALPHA)
        v_surf.fill((0, 0, 0, alpha))
        surf.blit(v_surf, (i, 0))
        surf.blit(v_surf, (width - 1 - i, 0))
    return surf
def make_number_surface(digit: str, font_size: int,
                        color: tuple = None) -> pygame.Surface:
    color = color or PALETTE["text_main"]
    pygame.font.init()
    font = pygame.font.SysFont("monospace", font_size, bold=True)
    text_surf = font.render(digit, True, color)
    return text_surf
class ParticleSystem:
    def __init__(self):
        self.particles: list[dict] = []
    def emit(self, x: float, y: float, color: tuple, count: int = 12):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(2, 7)
            self.particles.append({
                "x": x,
                "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": random.randint(15, 30),
                "max_life": 30,
                "color": color,
                "size": random.randint(2, 5),
            })
    def update(self):
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vx"] *= 0.92
            p["vy"] *= 0.92
            p["life"] -= 1
        self.particles = [p for p in self.particles if p["life"] > 0]
    def draw(self, surface: pygame.Surface):
        for p in self.particles:
            alpha_ratio = p["life"] / p["max_life"]
            r, g, b = p["color"]
            color = (r, g, b)
            size = max(1, int(p["size"] * alpha_ratio))
            pygame.draw.rect(surface, color,
                             (int(p["x"]), int(p["y"]), size, size))
