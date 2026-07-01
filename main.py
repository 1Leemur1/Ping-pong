import sys
import re
import math
import random
import argparse
import pygame
import settings as S
import numpy as np
from assets import (
    PALETTE,
    ParticleSystem,
    make_paddle_surface,
    make_ball_surface,
    make_background,
)
from entities import Paddle, Ball, AI
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="RETRO PONG — PixelArcade Edition"
    )
    parser.add_argument(
        "--mode", choices=["menu", "solo", "duel", "portfolio"], default="menu",
        help="Режим запуска: menu / solo / duel / portfolio"
    )
    parser.add_argument(
        "--diff", choices=["easy", "medium", "hard"], default="medium",
        help="Сложность ИИ (только для solo)"
    )
    parser.add_argument(
        "--fps", type=int, default=S.FPS,
        help=f"FPS (по умолчанию {S.FPS})"
    )
    parser.add_argument(
        "--win", type=int, default=S.WINNING_SCORE,
        help=f"Очков до победы (по умолчанию {S.WINNING_SCORE})"
    )
    parser.add_argument(
        "--debug", action="store_true",
        help="Debug-режим: hitbox-ы, FPS на экране"
    )
    return parser.parse_args()
_MODE_RE = re.compile(r"^(menu|solo|duel|portfolio)$")
_DIFF_RE = re.compile(r"^(easy|medium|hard)$")
_INT_RE  = re.compile(r"^\d+$")
def validate_args(args: argparse.Namespace) -> bool:
    if not _MODE_RE.match(args.mode):
        print(f"[ОШИБКА] Недопустимый режим: '{args.mode}'")
        return False
    if not _DIFF_RE.match(args.diff):
        print(f"[ОШИБКА] Недопустимая сложность: '{args.diff}'")
        return False
    if not _INT_RE.match(str(args.fps)) or not (10 <= args.fps <= 120):
        print(f"[ОШИБКА] FPS должен быть числом от 10 до 120, получено: '{args.fps}'")
        return False
    if not _INT_RE.match(str(args.win)) or not (1 <= args.win <= 50):
        print(f"[ОШИБКА] --win должен быть от 1 до 50, получено: '{args.win}'")
        return False
    return True
def load_fonts() -> dict:
    pygame.font.init()
    return {
        "huge":   pygame.font.SysFont("monospace", 80,  bold=True),
        "big":    pygame.font.SysFont("monospace", 48,  bold=True),
        "mid":    pygame.font.SysFont("monospace", 32,  bold=True),
        "small":  pygame.font.SysFont("monospace", 22,  bold=False),
        "tiny":   pygame.font.SysFont("monospace", 16,  bold=False),
    }
def make_beep(frequency: float, duration_ms: int = 60,
              volume: float = 0.4) -> pygame.mixer.Sound:
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    t = np.linspace(0, duration_ms / 1000, n_samples, endpoint=False)
    wave = (np.sin(2 * np.pi * frequency * t) * 32767 * volume).astype(np.int16)
    stereo = np.column_stack([wave, wave])
    sound = pygame.sndarray.make_sound(stereo)
    return sound
def load_sounds() -> dict:
    try:
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.mixer.init()
        import numpy
        return {
            "hit_paddle": make_beep(440, 50, 0.3),
            "hit_wall":   make_beep(300, 40, 0.2),
            "score":      make_beep(180, 120, 0.5),
            "win":        make_beep(660, 300, 0.5),
        }
    except Exception:
        return {}
def draw_text_center(surface: pygame.Surface, text: str,
                     font: pygame.font.Font,
                     y: int, color: tuple,
                     shadow: bool = True):
    if shadow:
        shadow_surf = font.render(text, True, (0, 0, 0))
        rx = surface.get_width() // 2 - shadow_surf.get_width() // 2
        surface.blit(shadow_surf, (rx + 3, y + 3))
    text_surf = font.render(text, True, color)
    rx = surface.get_width() // 2 - text_surf.get_width() // 2
    surface.blit(text_surf, (rx, y))
    return text_surf.get_height()
class Menu:
    def __init__(self, fonts: dict, bg: pygame.Surface):
        self.fonts = fonts
        self.bg = bg
        self.selected = 0
        self.phase = "main"
        self.tick = 0
        self.demo_balls: list[dict] = [
            {
                "x": random.uniform(200, 700),
                "y": random.uniform(100, 500),
                "vx": random.choice([-1, 1]) * random.uniform(1.5, 3.0),
                "vy": random.choice([-1, 1]) * random.uniform(1.5, 3.0),
            }
            for _ in range(5)
        ]
        self.particles = ParticleSystem()
    def handle_event(self, event: pygame.event.Event) -> str | None:
        if self.phase == "main":
            items = S.MENU_ITEMS
        else:
            items = S.DIFFICULTY_ITEMS
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(items)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(items)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._confirm(items)
            elif event.key == pygame.K_ESCAPE and self.phase == "difficulty":
                self.phase = "main"
                self.selected = 0
        return None
    def _confirm(self, items) -> str | None:
        _, action = items[self.selected]
        if self.phase == "main":
            if action == "portfolio":
                return "portfolio"
            elif action == "solo":
                self.phase = "difficulty"
                self.selected = 1
                return None
            elif action == "duel":
                return "duel"
            elif action == "quit":
                return "quit"
        else:
            return f"solo_{action}"
        return None
    def update(self):
        for b in self.demo_balls:
            b["x"] += b["vx"]
            b["y"] += b["vy"]
            if b["x"] < 20 or b["x"] > S.SCREEN_WIDTH - 20:
                b["vx"] *= -1
                self.particles.emit(b["x"], b["y"], PALETTE["ball"], count=5)
            if b["y"] < 20 or b["y"] > S.SCREEN_HEIGHT - 20:
                b["vy"] *= -1
                self.particles.emit(b["x"], b["y"], PALETTE["ball"], count=5)
        self.particles.update()
    def draw(self, surface: pygame.Surface, ball_tex: pygame.Surface):
        surface.blit(self.bg, (0, 0))
        for b in self.demo_balls:
            off = ball_tex.get_width() // 2
            surface.blit(ball_tex, (int(b["x"]) - off, int(b["y"]) - off))
        self.particles.draw(surface)
        overlay = pygame.Surface((S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 20, 155))
        surface.blit(overlay, (0, 0))
        pulse = abs(math.sin(self.tick * 0.04)) * 30
        title_color = (
            min(255, int(PALETTE["neon_green"][0] + pulse)),
            min(255, int(PALETTE["neon_green"][1] + pulse)),
            min(255, int(PALETTE["neon_green"][2] + pulse)),
        )
        draw_text_center(surface, S.MENU_TITLE,
                         self.fonts["huge"], 80, title_color)
        draw_text_center(surface, S.MENU_SUBTITLE,
                         self.fonts["small"], 175, PALETTE["text_dim"])
        if self.phase == "main":
            items = S.MENU_ITEMS
            prompt = "↑/↓  выбор    ENTER  подтвердить"
        else:
            items = S.DIFFICULTY_ITEMS
            prompt = "Выбери сложность ИИ"
        start_y = 250
        for i, (label, _) in enumerate(items):
            is_sel = i == self.selected
            if is_sel:
                box_w, box_h = 420, 52
                bx = S.SCREEN_WIDTH // 2 - box_w // 2
                by = start_y + i * 72 - 8
                alpha = int(150 + 100 * abs(math.sin(self.tick * 0.08)))
                sel_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
                pygame.draw.rect(sel_surf, (*PALETTE["neon_green"], alpha),
                                 (0, 0, box_w, box_h), 2, border_radius=6)
                pygame.draw.rect(sel_surf, (*PALETTE["neon_green"], 25),
                                 (0, 0, box_w, box_h), border_radius=6)
                surface.blit(sel_surf, (bx, by))
                color = PALETTE["neon_green"]
            else:
                color = PALETTE["text_dim"]
            draw_text_center(surface, label, self.fonts["mid"],
                             start_y + i * 72, color, shadow=is_sel)
        draw_text_center(surface, prompt,
                         self.fonts["tiny"], S.SCREEN_HEIGHT - 70,
                         PALETTE["text_dim"], shadow=False)
        controls = "  ·  ".join(S.CONTROLS_INFO)
        draw_text_center(surface, controls,
                         self.fonts["tiny"], S.SCREEN_HEIGHT - 45,
                         PALETTE["text_dim"], shadow=False)
class GameScene:
    def __init__(self, mode: str, diff: str, winning_score: int,
                 fonts: dict, bg: pygame.Surface,
                 textures: dict, sounds: dict, debug: bool = False):
        self.mode = mode
        self.diff = diff
        self.winning_score = winning_score
        self.fonts = fonts
        self.bg = bg
        self.textures = textures
        self.sounds = sounds
        self.debug = debug
        self.paddle_l = Paddle("left")
        self.paddle_r = Paddle("right")
        self.ball = Ball()
        self.particles = ParticleSystem()
        self.ai = AI(diff) if mode in ("solo", "portfolio") else None
        self.portfolio_index = 0
        self.state = S.MODE_PLAYING
        self.winner: str | None = None
        self.goal_delay = 0
        self.goal_message = ""
        self.flash_alpha = 0
    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "menu"
            if self.state == "portfolio_block":
                self.state = S.MODE_PLAYING
                self.ball.reset(towards="right")
                return None
            if event.key == pygame.K_p and self.state == S.MODE_PLAYING:
                self.state = S.MODE_PAUSED
            elif event.key == pygame.K_p and self.state == S.MODE_PAUSED:
                self.state = S.MODE_PLAYING
            if self.state == S.MODE_GAMEOVER:
                return "menu"
        return None
    def _get_input(self) -> tuple[int, int]:
        keys = pygame.key.get_pressed()
        d1 = 0
        if keys[S.KEYS_P1["up"]]:   d1 = -1
        if keys[S.KEYS_P1["down"]]: d1 =  1
        if self.mode in ("solo", "portfolio"):
            d2 = self.ai.decide(self.paddle_r, self.ball)
        else:
            d2 = 0
            if keys[S.KEYS_P2["up"]]:   d2 = -1
            if keys[S.KEYS_P2["down"]]: d2 =  1
        return d1, d2
    def update(self):
        if self.state in (S.MODE_PAUSED, S.MODE_GAMEOVER, "portfolio_block"):
            return
        if self.goal_delay > 0:
            self.goal_delay -= 1
            self.flash_alpha = max(0, self.flash_alpha - 10)
            return
        d1, d2 = self._get_input()
        self.paddle_l.move(d1)
        self.paddle_r.move(d2, speed=self.ai.speed if self.mode in ("solo", "portfolio") else S.PADDLE_SPEED)
        result = self.ball.update(self.paddle_l, self.paddle_r, self.particles)
        self.particles.update()
        if result == "right_scored":
            self.paddle_r.score += 1
            self._play("score")
            self._goal_event(f"  P2  +1  ", PALETTE["neon_blue"])
            self.ball.reset(towards="left")
            if self.mode == "portfolio":
                self.paddle_l.shrink(15)
        elif result == "left_scored":
            self.paddle_l.score += 1
            self._play("score")
            if self.mode == "portfolio":
                self.state = "portfolio_block"
                self.portfolio_index += 1
                if self.portfolio_index >= len(S.PORTFOLIO_BLOCKS):
                    self.winner = "P1"
                    self.state = S.MODE_GAMEOVER
                    self._play("win")
            else:
                self._goal_event(f"  P1  +1  ", PALETTE["neon_green"])
                self.ball.reset(towards="right")
        if self.mode != "portfolio":
            if (self.paddle_l.score >= self.winning_score or
                    self.paddle_r.score >= self.winning_score):
                self.winner = "P1" if self.paddle_l.score >= self.winning_score else "P2"
                self.state = S.MODE_GAMEOVER
                self._play("win")
    def _goal_event(self, msg: str, color: tuple):
        self.goal_delay = 90
        self.goal_message = msg
        self.flash_alpha = 140
    def _play(self, name: str):
        s = self.sounds.get(name)
        if s:
            try:
                s.play()
            except Exception:
                pass
    def draw(self, surface: pygame.Surface):
        surface.blit(self.bg, (0, 0))
        self.particles.draw(surface)
        self.paddle_l.draw(surface, self.textures["paddle_l"])
        self.paddle_r.draw(surface, self.textures["paddle_r"])
        self.ball.draw(surface, self.textures["ball"])
        if self.debug:
            pygame.draw.rect(surface, PALETTE["red"],
                             self.paddle_l.rect, 1)
            pygame.draw.rect(surface, PALETTE["red"],
                             self.paddle_r.rect, 1)
            br = self.ball.r
            pygame.draw.rect(surface, PALETTE["red"],
                             (int(self.ball.x - br), int(self.ball.y - br),
                              br * 2, br * 2), 1)
        score_text = f"{self.paddle_l.score}   :   {self.paddle_r.score}"
        draw_text_center(surface, score_text,
                         self.fonts["big"], 18, PALETTE["text_main"])
        p1_label = "P1"
        p2_label = "AI" if self.mode == "solo" else "P2"
        lf = self.fonts["tiny"]
        surface.blit(lf.render(p1_label, True, PALETTE["neon_green"]),
                     (S.SCREEN_WIDTH // 4, 18))
        p2_surf = lf.render(p2_label, True, PALETTE["neon_blue"])
        surface.blit(p2_surf,
                     (S.SCREEN_WIDTH * 3 // 4 - p2_surf.get_width(), 18))
        if self.mode == "solo" and self.debug:
            diff_surf = self.fonts["tiny"].render(
                f"diff={self.diff}  spd={self.ai.speed}", True, PALETTE["text_dim"])
            surface.blit(diff_surf, (10, S.SCREEN_HEIGHT - 24))
        if self.flash_alpha > 0:
            flash = pygame.Surface((S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 255, 255, self.flash_alpha))
            surface.blit(flash, (0, 0))
            draw_text_center(surface, self.goal_message,
                             self.fonts["mid"], S.SCREEN_HEIGHT // 2 - 20,
                             PALETTE["gold"])
        if self.state == "portfolio_block":
            block = S.PORTFOLIO_BLOCKS[self.portfolio_index - 1]
            ov = pygame.Surface((S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA)
            ov.fill((0, 0, 15, 230))
            surface.blit(ov, (0, 0))
            pygame.draw.rect(surface, PALETTE["neon_green"], 
                             (100, 80, S.SCREEN_WIDTH - 200, S.SCREEN_HEIGHT - 160), 
                             2, border_radius=8)
            draw_text_center(surface, block["title"], self.fonts["big"], 110, PALETTE["neon_green"])
            for i, line in enumerate(block["content"]):
                draw_text_center(surface, line, self.fonts["mid"], 200 + i * 45, PALETTE["text_main"])
            draw_text_center(surface, "Нажми любую клавишу для продолжения...", 
                             self.fonts["small"], S.SCREEN_HEIGHT - 140, PALETTE["text_dim"])
        if self.state == S.MODE_PAUSED:
            self._draw_overlay(surface, "ПАУЗА", "[P] продолжить   [ESC] меню")
        if self.state == S.MODE_GAMEOVER:
            color = PALETTE["neon_green"] if self.winner == "P1" else PALETTE["neon_blue"]
            self._draw_overlay(
                surface,
                f"{'Победил ' + self.winner}!",
                "Нажми любую клавишу → меню",
                color=color
            )
        if self.debug:
            fps_surf = self.fonts["tiny"].render(
                f"FPS: {int(pygame.time.Clock().get_fps())}",
                True, PALETTE["text_dim"])
            surface.blit(fps_surf, (S.SCREEN_WIDTH - fps_surf.get_width() - 8,
                                    S.SCREEN_HEIGHT - 22))
    def _draw_overlay(self, surface, headline, sub, color=None):
        color = color or PALETTE["text_main"]
        ov = pygame.Surface((S.SCREEN_WIDTH, S.SCREEN_HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 10, 180))
        surface.blit(ov, (0, 0))
        draw_text_center(surface, headline, self.fonts["big"],
                         S.SCREEN_HEIGHT // 2 - 60, color)
        draw_text_center(surface, sub, self.fonts["small"],
                         S.SCREEN_HEIGHT // 2 + 20, PALETTE["text_dim"])
def main():
    args = parse_args()
    if not validate_args(args):
        sys.exit(1)
    winning_score = args.win
    fps = args.fps
    debug = args.debug
    pygame.init()
    screen = pygame.display.set_mode((S.SCREEN_WIDTH, S.SCREEN_HEIGHT))
    pygame.display.set_caption(S.TITLE)
    clock = pygame.time.Clock()
    fonts   = load_fonts()
    sounds  = load_sounds()
    bg      = make_background(S.SCREEN_WIDTH, S.SCREEN_HEIGHT)
    textures = {
        "paddle_l": make_paddle_surface(S.PADDLE_WIDTH, S.PADDLE_HEIGHT,
                                        PALETTE["neon_green"]),
        "paddle_r": make_paddle_surface(S.PADDLE_WIDTH, S.PADDLE_HEIGHT,
                                        PALETTE["neon_blue"]),
        "ball":     make_ball_surface(S.BALL_RADIUS),
    }
    if args.mode == "menu":
        current = "menu"
        scene: GameScene | None = None
        menu = Menu(fonts, bg)
    else:
        current = "game"
        menu = Menu(fonts, bg)
        scene = GameScene(
            mode=args.mode,
            diff=args.diff,
            winning_score=winning_score,
            fonts=fonts, bg=bg,
            textures=textures, sounds=sounds,
            debug=debug
        )
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if current == "menu":
                result = menu.handle_event(event)
                if result == "quit":
                    running = False
                elif result == "portfolio":
                    current = "game"
                    scene = GameScene("portfolio", "medium", 8,
                                      fonts, bg, textures, sounds, debug)
                elif result == "duel":
                    current = "game"
                    scene = GameScene("duel", args.diff, winning_score,
                                      fonts, bg, textures, sounds, debug)
                elif result and result.startswith("solo_"):
                    diff = result.split("_", 1)[1]
                    current = "game"
                    scene = GameScene("solo", diff, winning_score,
                                      fonts, bg, textures, sounds, debug)
            elif current == "game" and scene:
                result = scene.handle_event(event)
                if result == "menu":
                    current = "menu"
                    menu = Menu(fonts, bg)
                    scene = None
        if current == "menu":
            menu.update()
            menu.draw(screen, textures["ball"])
        elif current == "game" and scene:
            scene.update()
            scene.draw(screen)
        pygame.display.flip()
        clock.tick(fps)
    pygame.quit()
    sys.exit(0)
if __name__ == "__main__":
    main()
