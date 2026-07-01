import math
import random
import pygame
import settings as S
from assets import PALETTE, ParticleSystem
class Paddle:
    def __init__(self, side: str):
        self.side = side
        self.w = S.PADDLE_WIDTH
        self.h = S.PADDLE_HEIGHT
        if side == "left":
            self.x = S.PADDLE_MARGIN
        else:
            self.x = S.SCREEN_WIDTH - S.PADDLE_MARGIN - self.w
        self.y = float(S.SCREEN_HEIGHT // 2 - self.h // 2)
        self.vy = 0.0                  
        self.score = 0
    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)
    def shrink(self, amount: int = 15, min_height: int = 25):
        self.h = max(min_height, self.h - amount)
    def move(self, direction: int, speed: float = S.PADDLE_SPEED):
        target_vy = direction * speed
        self.vy += (target_vy - self.vy) * 0.35
        self.y += self.vy
        self.y = max(0.0, min(float(S.SCREEN_HEIGHT - self.h), self.y))
    def draw(self, surface: pygame.Surface, texture: pygame.Surface):
        if texture.get_height() != self.h:
            scaled = pygame.transform.scale(texture, (texture.get_width(), self.h))
            surface.blit(scaled, (int(self.x), int(self.y)))
        else:
            surface.blit(texture, (int(self.x), int(self.y)))
class Ball:
    def __init__(self):
        self.r = S.BALL_RADIUS
        self.reset()
        self.trail: list[tuple[float, float]] = [] 
    def reset(self, towards: str = "random"):
        self.x = float(S.SCREEN_WIDTH  // 2)
        self.y = float(S.SCREEN_HEIGHT // 2)
        self.trail.clear() if hasattr(self, "trail") else None
        speed = S.BALL_SPEED_INIT
        angle = random.uniform(-math.pi / 4, math.pi / 4)
        if towards == "left":
            direction = -1
        elif towards == "right":
            direction = 1
        else:
            direction = random.choice([-1, 1])
        self.vx = direction * speed * math.cos(angle)
        self.vy = speed * math.sin(angle)
    def update(self, paddle_left: Paddle, paddle_right: Paddle,
               particles: ParticleSystem) -> str:
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy
        if self.y - self.r <= 0:
            self.y = float(self.r)
            self.vy = abs(self.vy)
            particles.emit(self.x, 0, PALETTE["ball"], count=6)
        elif self.y + self.r >= S.SCREEN_HEIGHT:
            self.y = float(S.SCREEN_HEIGHT - self.r)
            self.vy = -abs(self.vy)
            particles.emit(self.x, S.SCREEN_HEIGHT, PALETTE["ball"], count=6)
        if self._check_paddle(paddle_left):
            self.vx = abs(self.vx)
            self._add_spin(paddle_left)
            self._accelerate()
            particles.emit(self.x, self.y, PALETTE["neon_green"], count=14)
        elif self._check_paddle(paddle_right):
            self.vx = -abs(self.vx)
            self._add_spin(paddle_right)
            self._accelerate()
            particles.emit(self.x, self.y, PALETTE["neon_blue"], count=14)
        if self.x < 0:
            return "right_scored"
        if self.x > S.SCREEN_WIDTH:
            return "left_scored"
        return ""
    def _check_paddle(self, paddle: Paddle) -> bool:
        ball_rect = pygame.Rect(
            int(self.x - self.r), int(self.y - self.r),
            self.r * 2, self.r * 2
        )
        return ball_rect.colliderect(paddle.rect)
    def _add_spin(self, paddle: Paddle):
        relative_hit = (self.y - paddle.y) / paddle.h - 0.5   # [-0.5, 0.5]
        max_angle = math.pi / 3
        angle = relative_hit * max_angle
        speed = math.hypot(self.vx, self.vy)
        direction = 1 if self.vx > 0 else -1
        self.vx = direction * speed * math.cos(angle)
        self.vy = speed * math.sin(angle)
    def _accelerate(self):
        speed = math.hypot(self.vx, self.vy)
        speed = min(speed + S.BALL_SPEED_STEP, S.BALL_SPEED_MAX)
        total = math.hypot(self.vx, self.vy) or 1
        self.vx = self.vx / total * speed
        self.vy = self.vy / total * speed
    def draw(self, surface: pygame.Surface, texture: pygame.Surface):
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(180 * i / len(self.trail))
            size  = max(2, self.r * i // len(self.trail))
            trail_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*PALETTE["ball"], alpha),
                               (size, size), size)
            surface.blit(trail_surf, (int(tx) - size, int(ty) - size))
        offset = texture.get_width() // 2
        surface.blit(texture, (int(self.x) - offset, int(self.y) - offset))
class AI:
    COOLDOWN_MAP = {
        "easy":   40,
        "medium": 18,
        "hard":   5,
    }
    SPEED_MAP = {
        "easy":   S.AI_SPEED_EASY,
        "medium": S.AI_SPEED_MEDIUM,
        "hard":   S.AI_SPEED_HARD,
    }
    def __init__(self, difficulty: str = "medium"):
        self.difficulty = difficulty
        self.speed = self.SPEED_MAP.get(difficulty, S.AI_SPEED_MEDIUM)
        self.cooldown = self.COOLDOWN_MAP.get(difficulty, 18)
        self._target_y: float = S.SCREEN_HEIGHT / 2
        self._timer: int = 0
    def decide(self, paddle: Paddle, ball: Ball) -> int:
        self._timer += 1
        if self._timer >= self.cooldown:
            self._timer = 0
            self._target_y = ball.y
        center = paddle.y + paddle.h / 2
        dead_zone = 5
        if center < self._target_y - dead_zone:
            return 1
        elif center > self._target_y + dead_zone:
            return -1
        return 0
