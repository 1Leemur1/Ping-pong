SCREEN_WIDTH  = 900
SCREEN_HEIGHT = 600
FPS           = 60
TITLE         = "RETRO PONG · PixelArcade"
PADDLE_WIDTH  = 14
PADDLE_HEIGHT = 90
BALL_RADIUS   = 10
PADDLE_MARGIN = 24
PADDLE_SPEED  = 7
BALL_SPEED_INIT   = 6.0
BALL_SPEED_MAX    = 16.0
BALL_SPEED_STEP   = 0.35
AI_SPEED_EASY   = 4
AI_SPEED_MEDIUM = 6
AI_SPEED_HARD   = 9
WINNING_SCORE = 7
MODE_MENU = "menu"
MODE_PLAYING = "playing"
MODE_PAUSED = "paused"
MODE_GAMEOVER = "gameover"
MENU_TITLE = "RETRO  PONG"
MENU_SUBTITLE = "PixelArcade Edition"
MENU_ITEMS = [
    ("PORTFOLIO MODE",     "portfolio"),
    ("1 PLAYER  vs  AI",   "solo"),
    ("2 PLAYERS  vs  each other", "duel"),
    ("QUIT",               "quit"),
]
DIFFICULTY_ITEMS = [
    ("EASY",   "easy"),
    ("MEDIUM", "medium"),
    ("HARD",   "hard"),
]
CONTROLS_INFO = [
    "P1: W / S          P2: ↑ / ↓",
    "PAUSE: P           QUIT: ESC",
]
PORTFOLIO_BLOCKS = [
    {"title": "1. О СЕБЕ", "content": ["Имя: Алинур", "Возраст: 14", "Чем занимаюсь: В основном учусь и увлекаюсь робототехникой .", "Факт: Обожаю игры."]},
    {"title": "2. МОЯ ЦЕЛЬ", "content": ["Зачем пришел: Создавать крутые и полезные проекты.", "Цель: Стать Middle Python разработчиков."]},
    {"title": "3. КАК Я ПРИШЕЛ В IT", "content": ["Сначала просто играл в игры, потом стало интересно,", "как они работают изнутри. И меня затянуло"]},
    {"title": "4. МОЙ МЕНТОР", "content": ["Мой ментор из CapEducation всегда поддерживает", "и объясняет сложное простым языком."]},
    {"title": "5. ТОЧКА А -> ТОЧКА Б", "content": ["Точка А: Не знал синтаксиса.", "Точка Б: Создаю свои игры допустим эта"]},
    {"title": "6. ХОББИ И ИНТЕРЕСЫ", "content": ["Вне учебы люблю играть в видеоигры,", "читать насчет инженерий и изучать новые технологии."]},
    {"title": "7. МОИ ЛУЧШИЕ РАБОТЫ", "content": ["1. Игра Ping Pong ","2. Проект для Demo day в Oskemen Hub"]},
    {"title": "8. ССЫЛКА НА GITHUB", "content": ["Весь код этого проекта открыт!", "https://github.com/1Leemur1/Ping-pong.git"]}
]
DIFFICULTY_ITEMS = [
    ("EASY",   "easy"),
    ("MEDIUM", "medium"),
    ("HARD",   "hard"),
]
CONTROLS_INFO = [
    "P1: W / S          P2: ↑ / ↓",
    "PAUSE: P           QUIT: ESC",
]
import pygame
KEYS_P1 = {
    "up":   pygame.K_w,
    "down": pygame.K_s,}
KEYS_P2 = {
    "up":   pygame.K_UP,
    "down": pygame.K_DOWN,}
