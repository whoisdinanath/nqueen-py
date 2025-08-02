import pygame
import os
import json
import datetime
from src.gui.components import InputField, draw_rounded_rect, draw_modern_button
from src.gui.layout import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT, FPS

def get_user_parameters(win, clock, current_params, fonts):
    """Parameter input modal with live validation and buttons"""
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
                pygame.quit(); exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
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
                        if new_params["N"] < 4:
                            raise ValueError("Board size must be ≥ 4")
                        if not 0 <= new_params["mutation_rate"] <= 1:
                            raise ValueError("Mutation rate must be 0–1")
                        if new_params["max_generations"] < 1:
                            raise ValueError("Generations must be ≥ 1")
                        if new_params["population_size"] < 10:
                            raise ValueError("Population must be ≥ 10")
                        if new_params["max_stagnant"] < 1:
                            raise ValueError("Stagnant must be ≥ 1")
                        return new_params
                    except ValueError as e:
                        error_message = str(e)
                        error_timer = 3000
                elif btn_cancel.collidepoint(event.pos) or not modal_rect.collidepoint(event.pos):
                    return current_params
            for field in input_fields.values():
                field['field'].handle_event(event)

        for field in input_fields.values():
            field['field'].update(dt)
        if error_timer > 0:
            error_timer -= dt

        win.fill(COLORS['background'])
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(128)
        win.blit(overlay, (0, 0))

        draw_rounded_rect(win, COLORS['sidebar'], modal_rect, 12)
        pygame.draw.rect(win, COLORS['accent'], modal_rect, 2, border_radius=12)

        title_surface = fonts["medium"].render("Configure Parameters", True, COLORS['accent'])
        win.blit(title_surface, title_surface.get_rect(center=(modal_x + modal_width // 2, modal_y + 30)))

        for key, data in input_fields.items():
            label_surface = fonts["small"].render(data['label'], True, COLORS['text'])
            win.blit(label_surface, (modal_x + 20, data['y'] + 5))
            data['field'].draw(win)

        draw_modern_button(win, btn_apply, "Apply", btn_apply.collidepoint(pygame.mouse.get_pos()), fonts=fonts)
        draw_modern_button(win, btn_cancel, "Cancel", btn_cancel.collidepoint(pygame.mouse.get_pos()), fonts=fonts)

        if error_message and error_timer > 0:
            err_surface = fonts["small"].render(error_message, True, COLORS['warning'])
            err_rect = err_surface.get_rect(center=(modal_x + modal_width // 2, modal_y + 290))
            draw_rounded_rect(win, (80, 40, 40), pygame.Rect(err_rect.x - 10, err_rect.y - 5, err_rect.width + 20, err_rect.height + 10), 4)
            win.blit(err_surface, err_rect)

        pygame.display.flip()
        clock.tick(FPS)

def save_screenshot(surface, label="screenshot"):
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/{label}_{timestamp}.png"
    pygame.image.save(surface, filename)
    return filename

def save_solutions_to_json(current_params, solutions):
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/solutions_{timestamp}.json"
    data = {
        "parameters": current_params,
        "solutions": solutions,
        "timestamp": timestamp,
        "total_solutions": len(solutions)
    }
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    return filename
