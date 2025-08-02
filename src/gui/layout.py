# src/gui/layout.py

import pygame

# ------------------------
# UI Configuration
# ------------------------

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
SIDEBAR_WIDTH = 280
BOARD_SIZE = min(WINDOW_WIDTH - SIDEBAR_WIDTH - 40, WINDOW_HEIGHT - 80)
BOARD_X = 20
BOARD_Y = (WINDOW_HEIGHT - BOARD_SIZE) // 2
FPS = 60

# ------------------------
# Traditional Color Scheme
# ------------------------

COLORS = {
    'background': (245, 245, 240),
    'sidebar': (230, 230, 230),
    'accent': (90, 100, 160),
    'accent_hover': (110, 120, 180),
    'board_light': (240, 217, 181),
    'board_dark': (181, 136, 99),
    'queen': (200, 30, 30),
    'text': (20, 20, 20),
    'text_secondary': (90, 90, 90),
    'button': (210, 210, 210),
    'button_hover': (180, 180, 180),
    'success': (120, 200, 120),
    'warning': (255, 180, 80),
    'card_bg': (255, 255, 255)
}

# ------------------------
# Font Setup
# ------------------------

def load_fonts():
    return {
        "large": pygame.font.Font(None, 32),
        "medium": pygame.font.Font(None, 24),
        "small": pygame.font.Font(None, 18),
    }

def init_pygame():
    """Initializes Pygame and sets up the window and clock."""
    pygame.init()
    win = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("N-Queens Visualizer")
    clock = pygame.time.Clock()
    return win, clock
