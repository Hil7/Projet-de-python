"""Constantes communes : dimensions, physique, états et couleurs du jeu."""

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 32
CAR_ACCELERATION = 0.07
CAR_FREINAGE = 0.01
CAR_WIDTH = 30
CAR_HEIGHT = 50

# Paramètres du dérapage.
DRIFT_GRIP_FACTOR = 0.15  # Adhérence latérale conservée pendant un dérapage.
DRIFT_MIN_SPEED = 2.0  # Vitesse minimale (pixels par image) pour déraper.
DRIFT_STEER_BOOST = 1.2  # Amplification de la rotation pendant le dérapage.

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
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
