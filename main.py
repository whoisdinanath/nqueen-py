from src.gui.layout import init_pygame, load_fonts
from src.core.config import DEFAULT_PARAMS
from src.gui.screens import main_menu

def main():
    win, clock = init_pygame()
    fonts = load_fonts()  # Load and pass fonts as a dict
    current_params = DEFAULT_PARAMS.copy()
    main_menu(win, clock, current_params, fonts)  # PASS fonts

if __name__ == "__main__":
    main()
