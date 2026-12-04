"""Constantes communes : dimensions, physique, états et couleurs du jeu."""

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 32
GRID_COLS = 32
GRID_ROWS = 24

CAR_ACCELERATION = 0.07
CAR_FREINAGE = 0.01
CAR_WIDTH = 30
CAR_HEIGHT = 50

# Paramètres du dérapage.
DRIFT_GRIP_FACTOR = 0.35  # Adhérence latérale conservée pendant un dérapage.
DRIFT_MIN_SPEED = 1.0  # Vitesse minimale (pixels par image) pour déraper.
DRIFT_STEER_BOOST = 1.08  # Amplification de la rotation pendant le dérapage.

class GameState:
    """États possibles de l interface et de la partie."""

    MENU = "menu"
    TRACK_SELECTION = "track_selection"
    NAME_ENTRY = "name_entry"
    COUNTDOWN = "countdown"
    CAR_SELECTION = "car_selection"
    RACING = "racing"
    ROUND_RESULT = "round_result"
    FINISHED = "finished"
    EXIT_SCORE = "exit_score"

# Couleurs de l'interface.
COLOR_BG = (222, 184, 135)
COLOR_TEXT = (0, 0, 0)
COLOR_ACCENT = (139, 69, 19)
COLOR_PANEL = (222, 184, 135)
COLOR_PANEL_BORDER = (139, 69, 19)
