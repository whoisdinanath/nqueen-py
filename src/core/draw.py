# src/core/draw.py

import pygame
import os
from src.gui.layout import BOARD_SIZE, BOARD_X, BOARD_Y, SIDEBAR_WIDTH, WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from src.gui.components import draw_rounded_rect

# Try loading the queen image
try:
    QUEEN_IMG = pygame.image.load(os.path.join("assets", "blackQueen.png"))
except pygame.error:
    QUEEN_IMG = None

def draw_sidebar(surface):
    """Draws the vertical sidebar on the right."""
    sidebar_rect = pygame.Rect(WINDOW_WIDTH - SIDEBAR_WIDTH, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
    draw_rounded_rect(surface, COLORS['sidebar'], sidebar_rect, 0)
    pygame.draw.line(surface, COLORS['accent'], (WINDOW_WIDTH - SIDEBAR_WIDTH, 0), 
                     (WINDOW_WIDTH - SIDEBAR_WIDTH, WINDOW_HEIGHT), 1)

def draw_board(surface, board_size, queens=None):
    """Draws the chessboard and optional queens."""
    surface.fill(COLORS['background'])

    cell_size = BOARD_SIZE // board_size
    actual_board_size = cell_size * board_size
    board_x = BOARD_X + (BOARD_SIZE - actual_board_size) // 2
    board_y = BOARD_Y + (BOARD_SIZE - actual_board_size) // 2

    # Board background frame
    board_bg = pygame.Rect(board_x - 4, board_y - 4, actual_board_size + 8, actual_board_size + 8)
    draw_rounded_rect(surface, COLORS['card_bg'], board_bg, 8)

    # Draw cells
    for row in range(board_size):
        for col in range(board_size):
            color = COLORS['board_light'] if (row + col) % 2 == 0 else COLORS['board_dark']
            cell_rect = pygame.Rect(board_x + col * cell_size, board_y + row * cell_size, cell_size, cell_size)
            pygame.draw.rect(surface, color, cell_rect)

    # Draw queens if provided
    if queens:
        for row, col in enumerate(queens):
            if 0 <= col < board_size:
                x = board_x + col * cell_size
                y = board_y + row * cell_size

                if QUEEN_IMG:
                    scale_factor = min(0.8, (cell_size - 4) / max(QUEEN_IMG.get_width(), QUEEN_IMG.get_height()))
                    new_size = (int(QUEEN_IMG.get_width() * scale_factor), int(QUEEN_IMG.get_height() * scale_factor))
                    scaled = pygame.transform.scale(QUEEN_IMG, new_size)
                    surface.blit(scaled, (
                        x + (cell_size - scaled.get_width()) // 2,
                        y + (cell_size - scaled.get_height()) // 2
                    ))
                else:
                    cx = x + cell_size // 2
                    cy = y + cell_size // 2
                    radius = min(cell_size // 3, 15)
                    pygame.draw.circle(surface, COLORS['queen'], (cx, cy), radius)
                    pygame.draw.circle(surface, (255, 255, 255), (cx, cy), radius, 2)

    draw_sidebar(surface)
