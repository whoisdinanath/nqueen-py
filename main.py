# main.py
import pygame
import sys
import os
import json
import datetime
import math
from src.nqueen_ga import NQueenSolution
from src.nqueen_search import NQueenSearch
# Default parameters
DEFAULT_PARAMS = {
    "N": 20,
    "max_generations": 10000,
    "max_stagnant": 500,
    "population_size": 1000,
    "mutation_rate": 0.05
}

# Current parameters
current_params = DEFAULT_PARAMS

class InputField:
    """Text input field for pygame"""
    def __init__(self, x, y, width, height, initial_text="", placeholder=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = initial_text
        self.placeholder = placeholder
        self.active = False
        self.cursor_pos = len(initial_text)
        self.cursor_timer = 0
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            if self.active:
                # Set cursor position based on click
                relative_x = event.pos[0] - self.rect.x - 8
                char_width = font_small.size("A")[0]
                self.cursor_pos = min(len(self.text), max(0, relative_x // char_width))
        
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                if self.cursor_pos > 0:
                    self.text = self.text[:self.cursor_pos-1] + self.text[self.cursor_pos:]
                    self.cursor_pos -= 1
            elif event.key == pygame.K_DELETE:
                if self.cursor_pos < len(self.text):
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
        # Background
        bg_color = COLORS['accent'] if self.active else COLORS['button']
        border_color = COLORS['accent'] if self.active else (80, 80, 100)
        
        draw_rounded_rect(surface, bg_color, self.rect, 4)
        pygame.draw.rect(surface, border_color, self.rect, 1, border_radius=4)
        
        # Text
        display_text = self.text if self.text else self.placeholder
        text_color = COLORS['text'] if self.text else COLORS['text_secondary']
        
        text_surface = font_small.render(display_text, True, text_color)
        text_y = self.rect.y + (self.rect.height - text_surface.get_height()) // 2
        surface.blit(text_surface, (self.rect.x + 8, text_y))
        
        # Cursor
        if self.active and self.cursor_timer < 500:
            cursor_x = self.rect.x + 8
            if self.text:
                cursor_text = self.text[:self.cursor_pos]
                cursor_x += font_small.size(cursor_text)[0]
            
            cursor_y1 = self.rect.y + 4
            cursor_y2 = self.rect.y + self.rect.height - 4
            pygame.draw.line(surface, COLORS['text'], (cursor_x, cursor_y1), (cursor_x, cursor_y2), 1)

def get_user_parameters():
    """Create parameter input dialog using pygame"""
    modal_width, modal_height = 450, 400
    modal_x = (WINDOW_WIDTH - modal_width) // 2
    modal_y = (WINDOW_HEIGHT - modal_height) // 2
    modal_rect = pygame.Rect(modal_x, modal_y, modal_width, modal_height)

    error_message = ""
    error_timer = 0

    fields = {
        "Board Size (N)": ("N", str(current_params["N"])),
        "Max Generations": ("max_generations", str(current_params["max_generations"])),
        "Max Stagnation": ("max_stagnant", str(current_params["max_stagnant"])),
        "Population Size": ("population_size", str(current_params["population_size"])),
        "Mutation Rate (0-1)": ("mutation_rate", str(current_params["mutation_rate"]))
    }

    input_fields = {}
    field_y = modal_y + 80
    for label, (key, default_val) in fields.items():
        input_fields[key] = {
            'label': label,
            'field': InputField(modal_x + 180, field_y, 120, 30, default_val),
            'y': field_y
        }
        field_y += 50

    btn_apply = pygame.Rect(modal_x + 100, modal_y + 320, 100, 35)
    btn_cancel = pygame.Rect(modal_x + 220, modal_y + 320, 100, 35)

    while True:
        dt = clock.get_time()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return current_params
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if btn_apply.collidepoint(event.pos):
                    try:
                        new_params = {
                            "N": int(input_fields["N"]["field"].text),
                            "max_generations": int(input_fields["max_generations"]["field"].text),
                            "max_stagnant": int(input_fields["max_stagnant"]["field"].text),
                            "population_size": int(input_fields["population_size"]["field"].text),
                            "mutation_rate": float(input_fields["mutation_rate"]["field"].text)
                        }
                        # Validate
                        if new_params["N"] < 4: raise ValueError("Board size must be ≥ 4")
                        if not 0 <= new_params["mutation_rate"] <= 1: raise ValueError("Mutation rate must be 0–1")
                        if new_params["max_generations"] < 1: raise ValueError("Generations must be ≥ 1")
                        if new_params["population_size"] < 10: raise ValueError("Population must be ≥ 10")
                        if new_params["max_stagnant"] < 1: raise ValueError("Stagnant must be ≥ 1")
                        return new_params
                    except ValueError as e:
                        error_message = str(e)
                        error_timer = 3000
                elif btn_cancel.collidepoint(event.pos) or not modal_rect.collidepoint(event.pos):
                    return current_params

            for data in input_fields.values():
                data['field'].handle_event(event)

        for data in input_fields.values():
            data['field'].update(dt)
        if error_timer > 0:
            error_timer -= dt

        # Draw
        win.fill(COLORS['bg'])
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((0, 0, 0)); overlay.set_alpha(128)
        win.blit(overlay, (0, 0))

        draw_rounded_rect(win, COLORS['sidebar'], modal_rect, 12)
        pygame.draw.rect(win, COLORS['accent'], modal_rect, 2, border_radius=12)

        title_surface = font_medium.render("Configure Parameters", True, COLORS['accent'])
        win.blit(title_surface, title_surface.get_rect(center=(modal_x + modal_width // 2, modal_y + 30)))

        for key, data in input_fields.items():
            label_surface = font_small.render(data['label'], True, COLORS['text'])
            win.blit(label_surface, (modal_x + 20, data['y'] + 5))
            data['field'].draw(win)

        draw_modern_button(btn_apply, "Apply", btn_apply.collidepoint(pygame.mouse.get_pos()))
        draw_modern_button(btn_cancel, "Cancel", btn_cancel.collidepoint(pygame.mouse.get_pos()))

        if error_message and error_timer > 0:
            err_surface = font_small.render(error_message, True, COLORS['warning'])
            err_rect = err_surface.get_rect(center=(modal_x + modal_width // 2, modal_y + 290))
            draw_rounded_rect(win, (80, 40, 40), pygame.Rect(err_rect.x - 10, err_rect.y - 5, err_rect.width + 20, err_rect.height + 10), 4)
            win.blit(err_surface, err_rect)

        pygame.display.flip()
        clock.tick(FPS)


# Modern Config
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
SIDEBAR_WIDTH = 280
BOARD_SIZE = min(WINDOW_WIDTH - SIDEBAR_WIDTH - 40, WINDOW_HEIGHT - 80)
BOARD_X = 20
BOARD_Y = (WINDOW_HEIGHT - BOARD_SIZE) // 2

# Clean color scheme
COLORS = {
    'bg': (30, 30, 46),
    'sidebar': (24, 24, 37),
    'accent': (137, 180, 250),
    'accent_hover': (157, 200, 255),
    'board_light': (245, 245, 250),
    'board_dark': (200, 200, 210),
    'queen': (243, 139, 168),
    'text': (205, 214, 244),
    'text_secondary': (166, 173, 200),
    'button': (49, 50, 68),
    'button_hover': (69, 71, 90),
    'success': (166, 227, 161),
    'warning': (249, 226, 175),
    'card_bg': (40, 40, 59)
}

FPS = 60

# Pygame Init
pygame.init()
win = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("N-Queens Visualizer")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.Font(None, 32)
font_medium = pygame.font.Font(None, 24)
font_small = pygame.font.Font(None, 18)

# Load Queen Image
try:
    QUEEN_IMG = pygame.image.load(os.path.join("./assets", "blackQueen.png"))
except pygame.error:
    QUEEN_IMG = None

def draw_rounded_rect(surface, color, rect, radius=8):
    """Draw a rounded rectangle"""
    pygame.draw.rect(surface, color, rect, border_radius=radius)

def draw_modern_button(rect, text, hover=False, active=False, disabled=False):
    """Draw a clean modern button"""
    if disabled:
        color = (60, 60, 80)
        text_color = (120, 120, 140)
    elif active:
        color = COLORS['accent']
        text_color = (255, 255, 255)
    elif hover:
        color = COLORS['button_hover']
        text_color = COLORS['text']
    else:
        color = COLORS['button']
        text_color = COLORS['text']
    
    # Button background
    draw_rounded_rect(win, color, rect, 6)
    
    # Border
    if hover and not disabled:
        pygame.draw.rect(win, COLORS['accent'], rect, 1, border_radius=6)
    
    # Text
    label = font_small.render(text, True, text_color)
    text_rect = label.get_rect(center=rect.center)
    win.blit(label, text_rect)

def draw_info_card(x, y, width, height, title, content):
    """Draw a clean info card"""
    card_rect = pygame.Rect(x, y, width, height)
    
    # Card background
    draw_rounded_rect(win, COLORS['card_bg'], card_rect, 6)
    pygame.draw.rect(win, COLORS['accent'], card_rect, 1, border_radius=6)
    
    # Title
    title_surface = font_medium.render(title, True, COLORS['accent'])
    win.blit(title_surface, (x + 12, y + 12))
    
    # Content
    content_y = y + 35
    for line in content:
        # Handle long text by wrapping
        if len(line) > 30:
            words = line.split()
            current_line = ""
            for word in words:
                test_line = current_line + (" " if current_line else "") + word
                if len(test_line) <= 30:
                    current_line = test_line
                else:
                    if current_line:
                        text_surface = font_small.render(current_line, True, COLORS['text_secondary'])
                        win.blit(text_surface, (x + 12, content_y))
                        content_y += 16
                    current_line = word
            if current_line:
                text_surface = font_small.render(current_line, True, COLORS['text_secondary'])
                win.blit(text_surface, (x + 12, content_y))
                content_y += 16
        else:
            text_surface = font_small.render(line, True, COLORS['text_secondary'])
            win.blit(text_surface, (x + 12, content_y))
            content_y += 16

def save_screenshot(label):
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/{label}_{timestamp}.png"
    pygame.image.save(win, filename)
    return filename

def save_solutions_to_json(solutions):
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"output/solutions_{timestamp}.json"
    data = {
        "parameters": current_params,
        "solutions": solutions,
        "timestamp": timestamp,
        "total_solutions": len(solutions)
    }
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    return path

def draw_board(board_size, queens=None):
    """Draw the chess board with queens"""
    # Background
    win.fill(COLORS['bg'])
    
    # Calculate centered board position
    cell_size = BOARD_SIZE // board_size
    actual_board_size = cell_size * board_size
    board_x = BOARD_X + (BOARD_SIZE - actual_board_size) // 2
    board_y = BOARD_Y + (BOARD_SIZE - actual_board_size) // 2
    
    # Board background
    board_bg = pygame.Rect(board_x - 4, board_y - 4, actual_board_size + 8, actual_board_size + 8)
    draw_rounded_rect(win, COLORS['card_bg'], board_bg, 8)
    
    # Board cells
    for row in range(board_size):
        for col in range(board_size):
            color = COLORS['board_light'] if (row + col) % 2 == 0 else COLORS['board_dark']
            x = board_x + col * cell_size
            y = board_y + row * cell_size
            cell_rect = pygame.Rect(x, y, cell_size, cell_size)
            pygame.draw.rect(win, color, cell_rect)

    # Draw queens
    if queens:
        for row, col in enumerate(queens):
            if 0 <= col < board_size:  # Ensure valid position
                x = board_x + col * cell_size
                y = board_y + row * cell_size
                
                if QUEEN_IMG:
                    # Scale and center the queen image
                    scale_factor = min(0.8, (cell_size - 4) / max(QUEEN_IMG.get_width(), QUEEN_IMG.get_height()))
                    new_size = (int(QUEEN_IMG.get_width() * scale_factor), 
                               int(QUEEN_IMG.get_height() * scale_factor))
                    scaled_queen = pygame.transform.scale(QUEEN_IMG, new_size)
                    queen_x = x + (cell_size - scaled_queen.get_width()) // 2
                    queen_y = y + (cell_size - scaled_queen.get_height()) // 2
                    win.blit(scaled_queen, (queen_x, queen_y))
                else:
                    # Fallback circle
                    cx = x + cell_size // 2
                    cy = y + cell_size // 2
                    radius = min(cell_size // 3, 15)
                    pygame.draw.circle(win, COLORS['queen'], (cx, cy), radius)
                    pygame.draw.circle(win, (255, 255, 255), (cx, cy), radius, 2)

    # Draw sidebar
    draw_sidebar()

def draw_sidebar():
    """Draw the sidebar background"""
    sidebar_rect = pygame.Rect(WINDOW_WIDTH - SIDEBAR_WIDTH, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
    draw_rounded_rect(win, COLORS['sidebar'], sidebar_rect, 0)
    pygame.draw.line(win, COLORS['accent'], (WINDOW_WIDTH - SIDEBAR_WIDTH, 0), 
                     (WINDOW_WIDTH - SIDEBAR_WIDTH, WINDOW_HEIGHT), 1)

def show_notification(text, timer_ref, duration=2000):
    """Helper to show notifications"""
    timer_ref[0] = duration
    return text

def run_static_mode():
    """Static mode - view all solutions"""
    solver = NQueenSolution(current_params["N"], current_params["population_size"], 
                           current_params["max_generations"], current_params["max_stagnant"], 
                           current_params["mutation_rate"])
    solutions = solver.evolve()
    index = 0
    notification = ""
    notification_timer = [0]

    while True:
        clock.tick(FPS)
        dt = clock.get_time()
        
        draw_board(current_params["N"], solutions[index] if solutions else None)

        # Sidebar content
        sidebar_x = WINDOW_WIDTH - SIDEBAR_WIDTH + 15
        
        # Title
        title = font_large.render("Static Mode", True, COLORS['accent'])
        win.blit(title, (sidebar_x, 20))
        
        # Solution info card
        draw_info_card(sidebar_x, 60, SIDEBAR_WIDTH - 30, 80, "Solution Info", [
            f"Solution {index + 1} of {len(solutions)}",
            f"Board Size: {current_params['N']}x{current_params['N']}",
            f"Total Solutions: {len(solutions)}"
        ])
        
        # Navigation buttons
        btn_prev = pygame.Rect(sidebar_x, 160, 110, 35)
        btn_next = pygame.Rect(sidebar_x + 120, 160, 110, 35)
        
        mouse_pos = pygame.mouse.get_pos()
        
        draw_modern_button(btn_prev, "Previous", btn_prev.collidepoint(mouse_pos), 
                          False, index == 0)
        draw_modern_button(btn_next, "Next", btn_next.collidepoint(mouse_pos), 
                          False, index >= len(solutions) - 1)
        
        # Export button
        btn_export = pygame.Rect(sidebar_x, 210, SIDEBAR_WIDTH - 30, 35)
        draw_modern_button(btn_export, "Export as JSON", btn_export.collidepoint(mouse_pos))
        
        # Controls info
        draw_info_card(sidebar_x, 260, SIDEBAR_WIDTH - 30, 100, "Controls", [
            "Arrow Keys: Navigate",
            "Mouse: Click buttons",
            "Esc: Back to menu"
        ])
        
        # Back button
        btn_back = pygame.Rect(sidebar_x, 380, SIDEBAR_WIDTH - 30, 35)
        draw_modern_button(btn_back, "Back to Menu", btn_back.collidepoint(mouse_pos))
        
        # Notification
        if notification and notification_timer[0] > 0:
            notification_timer[0] -= dt
            notif_surf = font_small.render(notification, True, COLORS['success'])
            notif_rect = notif_surf.get_rect(center=(sidebar_x + (SIDEBAR_WIDTH - 30) // 2, 450))
            
            # Background
            bg_rect = pygame.Rect(notif_rect.x - 8, notif_rect.y - 4, 
                                notif_rect.width + 16, notif_rect.height + 8)
            draw_rounded_rect(win, COLORS['card_bg'], bg_rect, 4)
            win.blit(notif_surf, notif_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT and index < len(solutions) - 1:
                    index += 1
                elif event.key == pygame.K_LEFT and index > 0:
                    index -= 1
                elif event.key == pygame.K_ESCAPE:
                    return
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if btn_prev.collidepoint(event.pos) and index > 0:
                    index -= 1
                elif btn_next.collidepoint(event.pos) and index < len(solutions) - 1:
                    index += 1
                elif btn_export.collidepoint(event.pos):
                    filename = save_solutions_to_json(solutions)
                    notification = show_notification(f"Exported: {os.path.basename(filename)}", 
                                                   notification_timer)
                elif btn_back.collidepoint(event.pos):
                    return

def run_step_mode():
    """Step mode - watch evolution"""
    searcher = NQueenSearch(current_params["N"], current_params["population_size"],
                           current_params["max_generations"], current_params["max_stagnant"],
                           current_params["mutation_rate"])
    best, steps = searcher.run()
    index = 0
    animating = False
    animation_timer = 0
    notification = ""
    notification_timer = [0]

    while True:
        clock.tick(FPS)
        dt = clock.get_time()
        
        draw_board(current_params["N"], steps[index] if steps else None)

        # Sidebar content
        sidebar_x = WINDOW_WIDTH - SIDEBAR_WIDTH + 15
        
        # Title
        title = font_large.render("Step Mode", True, COLORS['accent'])
        win.blit(title, (sidebar_x, 20))
        
        # Progress bar
        if steps:
            progress = (index + 1) / len(steps)
            progress_rect = pygame.Rect(sidebar_x, 55, SIDEBAR_WIDTH - 30, 6)
            pygame.draw.rect(win, (60, 60, 80), progress_rect, border_radius=3)
            fill_rect = pygame.Rect(sidebar_x, 55, int((SIDEBAR_WIDTH - 30) * progress), 6)
            pygame.draw.rect(win, COLORS['accent'], fill_rect, border_radius=3)
        
        # Evolution info
        draw_info_card(sidebar_x, 75, SIDEBAR_WIDTH - 30, 80, "Evolution Info", [
            f"Generation {index + 1} of {len(steps)}",
            f"Board Size: {current_params['N']}x{current_params['N']}",
            f"Population: {current_params['population_size']}"
        ])
        
        # Control buttons
        btn_play = pygame.Rect(sidebar_x, 175, 110, 35)
        btn_step = pygame.Rect(sidebar_x + 120, 175, 110, 35)
        btn_screenshot = pygame.Rect(sidebar_x, 225, SIDEBAR_WIDTH - 30, 35)
        
        mouse_pos = pygame.mouse.get_pos()
        
        play_text = "Pause" if animating else "Play"
        draw_modern_button(btn_play, play_text, btn_play.collidepoint(mouse_pos), animating)
        draw_modern_button(btn_step, "Step", btn_step.collidepoint(mouse_pos), 
                          False, index >= len(steps) - 1)
        draw_modern_button(btn_screenshot, "Save Screenshot", btn_screenshot.collidepoint(mouse_pos))
        
        # Controls info
        draw_info_card(sidebar_x, 280, SIDEBAR_WIDTH - 30, 100, "Controls", [
            "Space: Play/Pause",
            "Arrow Keys: Navigate",
            "Mouse: Click buttons",
            "Esc: Back to menu"
        ])
        
        # Back button
        btn_back = pygame.Rect(sidebar_x, 400, SIDEBAR_WIDTH - 30, 35)
        draw_modern_button(btn_back, "Back to Menu", btn_back.collidepoint(mouse_pos))
        
        # Notification
        if notification and notification_timer[0] > 0:
            notification_timer[0] -= dt
            notif_surf = font_small.render(notification, True, COLORS['success'])
            notif_rect = notif_surf.get_rect(center=(sidebar_x + (SIDEBAR_WIDTH - 30) // 2, 470))
            
            # Background
            bg_rect = pygame.Rect(notif_rect.x - 8, notif_rect.y - 4, 
                                notif_rect.width + 16, notif_rect.height + 8)
            draw_rounded_rect(win, COLORS['card_bg'], bg_rect, 4)
            win.blit(notif_surf, notif_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT and index < len(steps) - 1:
                    index += 1
                elif event.key == pygame.K_LEFT and index > 0:
                    index -= 1
                elif event.key == pygame.K_SPACE:
                    animating = not animating
                elif event.key == pygame.K_ESCAPE:
                    return
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if btn_play.collidepoint(event.pos):
                    animating = not animating
                elif btn_step.collidepoint(event.pos) and index < len(steps) - 1:
                    index += 1
                elif btn_screenshot.collidepoint(event.pos):
                    filename = save_screenshot("step")
                    notification = show_notification("Screenshot saved!", notification_timer)
                elif btn_back.collidepoint(event.pos):
                    return

        # Animation logic
        if animating and steps:
            animation_timer += dt
            if animation_timer > 500 and index < len(steps) - 1:
                index += 1
                animation_timer = 0
            elif index >= len(steps) - 1:
                animating = False

def main_menu():
    """Main menu with parameter configuration"""
    global current_params
    
    while True:
        clock.tick(FPS)
        
        # Background
        win.fill(COLORS['bg'])
        
        # Title
        title_text = "N-Queens Visualizer"
        title_surface = font_large.render(title_text, True, COLORS['text'])
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 120))
        win.blit(title_surface, title_rect)
        
        # Subtitle
        subtitle = f"Solving {current_params['N']}x{current_params['N']} Queens Problem"
        subtitle_surface = font_medium.render(subtitle, True, COLORS['text_secondary'])
        subtitle_rect = subtitle_surface.get_rect(center=(WINDOW_WIDTH // 2, 150))
        win.blit(subtitle_surface, subtitle_rect)

        # Mode buttons
        button_width, button_height = 320, 50
        button_spacing = 20
        start_y = 220
        
        button1 = pygame.Rect((WINDOW_WIDTH - button_width) // 2, start_y, button_width, button_height)
        button2 = pygame.Rect((WINDOW_WIDTH - button_width) // 2, 
                             start_y + button_height + button_spacing, button_width, button_height)
        button3 = pygame.Rect((WINDOW_WIDTH - button_width) // 2, 
                             start_y + 2 * (button_height + button_spacing), button_width, button_height)

        mouse_pos = pygame.mouse.get_pos()
        hover1 = button1.collidepoint(mouse_pos)
        hover2 = button2.collidepoint(mouse_pos)
        hover3 = button3.collidepoint(mouse_pos)

        draw_modern_button(button1, "Static Mode - View All Solutions", hover1)
        draw_modern_button(button2, "Step Mode - Watch Evolution", hover2)
        draw_modern_button(button3, "Configure Parameters", hover3)

        # Parameters info panel
        info_y = start_y + 3 * (button_height + button_spacing) + 30
        info_rect = pygame.Rect(50, info_y, WINDOW_WIDTH - 100, 140)
        draw_rounded_rect(win, COLORS['card_bg'], info_rect, 8)
        pygame.draw.rect(win, COLORS['accent'], info_rect, 1, border_radius=8)
        
        info_title = font_medium.render("Current Parameters", True, COLORS['accent'])
        win.blit(info_title, (info_rect.x + 20, info_rect.y + 15))
        
        # Parameters in two columns
        left_params = [
            f"Board Size: {current_params['N']}x{current_params['N']}",
            f"Population Size: {current_params['population_size']}",
            f"Max Generations: {current_params['max_generations']}"
        ]
        
        right_params = [
            f"Mutation Rate: {current_params['mutation_rate']}",
            f"Max Stagnant: {current_params['max_stagnant']}"
        ]
        
        # Left column
        for i, text in enumerate(left_params):
            text_surface = font_small.render(text, True, COLORS['text_secondary'])
            win.blit(text_surface, (info_rect.x + 20, info_rect.y + 50 + i * 20))
        
        # Right column
        for i, text in enumerate(right_params):
            text_surface = font_small.render(text, True, COLORS['text_secondary'])
            win.blit(text_surface, (info_rect.x + 300, info_rect.y + 50 + i * 20))

        # Controls hint
        controls_text = "[1] Static Mode  [2] Step Mode  [3] Configure  [Esc] Quit"
        controls_surface = font_small.render(controls_text, True, COLORS['text_secondary'])
        controls_rect = controls_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 30))
        win.blit(controls_surface, controls_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    run_static_mode()
                elif event.key == pygame.K_2:
                    run_step_mode()
                elif event.key == pygame.K_3:
                    new_params = get_user_parameters()
                    if new_params != current_params:
                        current_params.update(new_params)
                        continue
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if hover1:
                    run_static_mode()
                elif hover2:
                    run_step_mode()
                elif hover3:
                    new_params = get_user_parameters()
                    if new_params != current_params:
                        current_params.update(new_params)
                        continue

if __name__ == "__main__":
    main_menu()