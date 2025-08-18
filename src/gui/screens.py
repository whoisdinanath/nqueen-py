# src/gui/screens.py

import pygame
import sys
from src.core.draw import draw_board
from src.core.logic import save_screenshot, save_solutions_to_json, get_user_parameters
from src.gui.components import draw_modern_button, draw_info_card
from src.gui.layout import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT, SIDEBAR_WIDTH, FPS
from src.nqueen_ga import NQueenSolution
from src.nqueen_search import NQueenSearch

def show_notification(surface, fonts, text, timer_ref, y_offset):
    """Simple floating notification"""
    if timer_ref[0] <= 0:
        return
    notif_surf = fonts["small"].render(text, True, COLORS['success'])
    notif_rect = notif_surf.get_rect(center=(WINDOW_WIDTH - SIDEBAR_WIDTH // 2, y_offset))
    bg_rect = pygame.Rect(notif_rect.x - 8, notif_rect.y - 4, notif_rect.width + 16, notif_rect.height + 8)
    pygame.draw.rect(surface, COLORS['card_bg'], bg_rect, border_radius=4)
    surface.blit(notif_surf, notif_rect)
    timer_ref[0] -= 16

def run_static_mode(win, clock, current_params, fonts):
    solver = NQueenSolution(**current_params)
    solutions = solver.evolve()
    index = 0
    notif_timer = [0]
    notification = ""

    while True:
        clock.tick(FPS)
        draw_board(win, current_params["N"], solutions[index] if solutions else None)

        sidebar_x = WINDOW_WIDTH - SIDEBAR_WIDTH + 15
        win.blit(fonts["large"].render("Static Mode", True, COLORS['accent']), (sidebar_x, 20))

        # Get known solution counts for reference
        known_counts = {4: 2, 6: 4, 8: 92, 10: 724, 12: 14200}
        expected = known_counts.get(current_params['N'], '?')
        
        draw_info_card(win, sidebar_x, 60, SIDEBAR_WIDTH - 30, 100, "Solution Info", [
            f"Solution {index + 1} of {len(solutions)}",
            f"Board: {current_params['N']}x{current_params['N']}",
            f"Found: {len(solutions)} solutions",
            f"Expected: {expected} total",
            f"GA Coverage: {len(solutions)}/{expected}" if isinstance(expected, int) else f"Coverage: {len(solutions)}/?"
        ])

        btn_prev = pygame.Rect(sidebar_x, 180, 110, 35)
        btn_next = pygame.Rect(sidebar_x + 120, 180, 110, 35)
        btn_export = pygame.Rect(sidebar_x, 230, SIDEBAR_WIDTH - 30, 35)
        btn_back = pygame.Rect(sidebar_x, 280, SIDEBAR_WIDTH - 30, 35)

        mouse = pygame.mouse.get_pos()
        draw_modern_button(win, btn_prev, "Previous", btn_prev.collidepoint(mouse), False, index == 0)
        draw_modern_button(win, btn_next, "Next", btn_next.collidepoint(mouse), False, index >= len(solutions) - 1)
        draw_modern_button(win, btn_export, "Export JSON", btn_export.collidepoint(mouse))
        draw_modern_button(win, btn_back, "Back to Menu", btn_back.collidepoint(mouse))

        show_notification(win, fonts, notification, notif_timer, 340)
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
                    filename = save_solutions_to_json(current_params, solutions)
                    notification = f"Exported: {filename}"
                    notif_timer[0] = 2000
                elif btn_back.collidepoint(event.pos):
                    return

def run_step_mode(win, clock, current_params, fonts):
    searcher = NQueenSearch(**current_params)
    best, steps = searcher.run()
    index = 0
    animating = False
    animation_timer = 0
    notif_timer = [0]
    notification = ""

    while True:
        clock.tick(FPS)
        dt = clock.get_time()
        draw_board(win, current_params["N"], steps[index] if steps else None)

        sidebar_x = WINDOW_WIDTH - SIDEBAR_WIDTH + 15
        win.blit(fonts["large"].render("Step Mode", True, COLORS['accent']), (sidebar_x, 20))

        if steps:
            progress = (index + 1) / len(steps)
            bar_rect = pygame.Rect(sidebar_x, 55, SIDEBAR_WIDTH - 30, 6)
            pygame.draw.rect(win, (60, 60, 80), bar_rect, border_radius=3)
            pygame.draw.rect(win, COLORS['accent'], bar_rect.copy().inflate(-int((1 - progress) * bar_rect.width), 0), border_radius=3)

        draw_info_card(win, sidebar_x, 70, SIDEBAR_WIDTH - 30, 80, "Evolution Info", [
            f"Generation {index + 1} / {len(steps)}",
            f"Board: {current_params['N']}x{current_params['N']}"
        ])

        btn_play = pygame.Rect(sidebar_x, 170, 110, 35)
        btn_step = pygame.Rect(sidebar_x + 120, 170, 110, 35)
        btn_save = pygame.Rect(sidebar_x, 220, SIDEBAR_WIDTH - 30, 35)
        btn_back = pygame.Rect(sidebar_x, 270, SIDEBAR_WIDTH - 30, 35)

        mouse = pygame.mouse.get_pos()
        draw_modern_button(win, btn_play, "Pause" if animating else "Play", btn_play.collidepoint(mouse))
        draw_modern_button(win, btn_step, "Step", btn_step.collidepoint(mouse), False, index >= len(steps) - 1)
        draw_modern_button(win, btn_save, "Save Screenshot", btn_save.collidepoint(mouse))
        draw_modern_button(win, btn_back, "Back to Menu", btn_back.collidepoint(mouse))

        show_notification(win, fonts, notification, notif_timer, 330)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    animating = not animating
                elif event.key == pygame.K_RIGHT and index < len(steps) - 1:
                    index += 1
                elif event.key == pygame.K_LEFT and index > 0:
                    index -= 1
                elif event.key == pygame.K_ESCAPE:
                    return
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if btn_play.collidepoint(event.pos):
                    animating = not animating
                elif btn_step.collidepoint(event.pos) and index < len(steps) - 1:
                    index += 1
                elif btn_save.collidepoint(event.pos):
                    filename = save_screenshot(win, "step")
                    notification = f"Screenshot saved: {filename}"
                    notif_timer[0] = 2000
                elif btn_back.collidepoint(event.pos):
                    return

        if animating and steps:
            animation_timer += dt
            if animation_timer > 500 and index < len(steps) - 1:
                index += 1
                animation_timer = 0
            elif index >= len(steps) - 1:
                animating = False

def main_menu(win, clock, current_params, fonts):
    while True:
        clock.tick(FPS)
        win.fill(COLORS['background'])

        title = fonts["large"].render("N-Queens Visualizer", True, COLORS['text'])
        subtitle = fonts["medium"].render(f"{current_params['N']}x{current_params['N']} Board", True, COLORS['text_secondary'])
        win.blit(title, title.get_rect(center=(WINDOW_WIDTH // 2, 100)))
        win.blit(subtitle, subtitle.get_rect(center=(WINDOW_WIDTH // 2, 135)))

        button_width, button_height = 300, 50
        spacing = 20
        start_y = 200
        buttons = [
            pygame.Rect((WINDOW_WIDTH - button_width) // 2, start_y, button_width, button_height),
            pygame.Rect((WINDOW_WIDTH - button_width) // 2, start_y + button_height + spacing, button_width, button_height),
            pygame.Rect((WINDOW_WIDTH - button_width) // 2, start_y + 2 * (button_height + spacing), button_width, button_height),
        ]

        mouse = pygame.mouse.get_pos()
        draw_modern_button(win, buttons[0], "Static Mode", buttons[0].collidepoint(mouse))
        draw_modern_button(win, buttons[1], "Step Mode", buttons[1].collidepoint(mouse))
        draw_modern_button(win, buttons[2], "Configure Parameters", buttons[2].collidepoint(mouse))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    run_static_mode(win, clock, current_params, fonts)
                elif event.key == pygame.K_2:
                    run_step_mode(win, clock, current_params, fonts)
                elif event.key == pygame.K_3:
                    updated = get_user_parameters(win, clock, current_params)
                    current_params.update(updated)
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if buttons[0].collidepoint(event.pos):
                    run_static_mode(win, clock, current_params, fonts)
                elif buttons[1].collidepoint(event.pos):
                    run_step_mode(win, clock, current_params, fonts)
                elif buttons[2].collidepoint(event.pos):
                    updated = get_user_parameters(win, clock, current_params, fonts)
                    current_params.update(updated)
