# src/gui/components.py

import pygame
from src.gui.layout import COLORS

def draw_rounded_rect(surface, color, rect, radius=8):
    """Draw a rounded rectangle"""
    pygame.draw.rect(surface, color, rect, border_radius=radius)

def draw_modern_button(surface, rect, text, hover=False, active=False, disabled=False, fonts=None):
    """Draw a clean, traditional-style button"""
    font = fonts["small"] if fonts else pygame.font.Font(None, 18)

    if disabled:
        color = (180, 180, 180)
        text_color = (100, 100, 100)
    elif active:
        color = COLORS['accent']
        text_color = (255, 255, 255)
    elif hover:
        color = COLORS['button_hover']
        text_color = COLORS['text']
    else:
        color = COLORS['button']
        text_color = COLORS['text']
    
    draw_rounded_rect(surface, color, rect, 6)

    if hover and not disabled:
        pygame.draw.rect(surface, COLORS['accent'], rect, 1, border_radius=6)

    label = font.render(text, True, text_color)
    text_rect = label.get_rect(center=rect.center)
    surface.blit(label, text_rect)

class InputField:
    """Simple text input field"""
    def __init__(self, x, y, width, height, initial_text="", placeholder="", font=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = initial_text
        self.placeholder = placeholder
        self.active = False
        self.cursor_pos = len(initial_text)
        self.cursor_timer = 0
        self.font = font or pygame.font.Font(None, 18)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            if self.active:
                relative_x = event.pos[0] - self.rect.x - 8
                char_width = self.font.size("A")[0]
                self.cursor_pos = min(len(self.text), max(0, relative_x // char_width))
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE and self.cursor_pos > 0:
                self.text = self.text[:self.cursor_pos-1] + self.text[self.cursor_pos:]
                self.cursor_pos -= 1
            elif event.key == pygame.K_DELETE and self.cursor_pos < len(self.text):
                self.text = self.text[:self.cursor_pos] + self.text[self.cursor_pos+1:]
            elif event.key == pygame.K_LEFT:
                self.cursor_pos = max(0, self.cursor_pos - 1)
            elif event.key == pygame.K_RIGHT:
                self.cursor_pos = min(len(self.text), self.cursor_pos + 1)
            elif event.key == pygame.K_HOME:
                self.cursor_pos = 0
            elif event.key == pygame.K_END:
                self.cursor_pos = len(self.text)
            elif event.unicode.isprintable() and len(self.text) < 20:
                self.text = self.text[:self.cursor_pos] + event.unicode + self.text[self.cursor_pos:]
                self.cursor_pos += 1

    def update(self, dt):
        self.cursor_timer += dt
        if self.cursor_timer > 1000:
            self.cursor_timer = 0

    def draw(self, surface):
        bg_color = COLORS['accent'] if self.active else COLORS['button']
        border_color = COLORS['accent'] if self.active else (120, 120, 140)

        draw_rounded_rect(surface, bg_color, self.rect, 4)
        pygame.draw.rect(surface, border_color, self.rect, 1, border_radius=4)

        display_text = self.text if self.text else self.placeholder
        text_color = COLORS['text'] if self.text else COLORS['text_secondary']

        text_surface = self.font.render(display_text, True, text_color)
        surface.blit(text_surface, (self.rect.x + 8, self.rect.y + (self.rect.height - text_surface.get_height()) // 2))

        if self.active and self.cursor_timer < 500:
            cursor_x = self.rect.x + 8 + self.font.size(self.text[:self.cursor_pos])[0]
            cursor_y1 = self.rect.y + 4
            cursor_y2 = self.rect.y + self.rect.height - 4
            pygame.draw.line(surface, COLORS['text'], (cursor_x, cursor_y1), (cursor_x, cursor_y2), 1)

def draw_info_card(surface, x, y, width, height, title, content, fonts=None):
    """Draw a styled card with a title and content lines"""
    font_title = fonts["medium"] if fonts else pygame.font.Font(None, 24)
    font_content = fonts["small"] if fonts else pygame.font.Font(None, 18)

    card_rect = pygame.Rect(x, y, width, height)
    draw_rounded_rect(surface, COLORS['card_bg'], card_rect, 6)
    pygame.draw.rect(surface, COLORS['accent'], card_rect, 1, border_radius=6)

    title_surface = font_title.render(title, True, COLORS['accent'])
    surface.blit(title_surface, (x + 12, y + 12))

    content_y = y + 35
    for line in content:
        if len(line) > 30:
            words = line.split()
            current_line = ""
            for word in words:
                test_line = current_line + (" " if current_line else "") + word
                if len(test_line) <= 30:
                    current_line = test_line
                else:
                    text_surface = font_content.render(current_line, True, COLORS['text_secondary'])
                    surface.blit(text_surface, (x + 12, content_y))
                    content_y += 16
                    current_line = word
            if current_line:
                text_surface = font_content.render(current_line, True, COLORS['text_secondary'])
                surface.blit(text_surface, (x + 12, content_y))
                content_y += 16
        else:
            text_surface = font_content.render(line, True, COLORS['text_secondary'])
            surface.blit(text_surface, (x + 12, content_y))
            content_y += 16
