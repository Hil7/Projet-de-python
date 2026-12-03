
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 32
GRID_COLS = 32
GRID_ROWS = 24

CAR_ACCELERATION = 0.1
CAR_FREINAGE = 0.01
CAR_WIDTH = 30
CAR_HEIGHT = 50

# --- Drift ---
DRIFT_GRIP_FACTOR = 0.35   # adherence conservee pendant une derive naturelle
DRIFT_MIN_SPEED = 1.0      # vitesse mini (px/frame) pour declencher une derive
DRIFT_STEER_BOOST = 1.08   # leger supplement de rotation pendant la derive


class GameState:
    MENU = "menu"
    TRACK_SELECTION = "track_selection"
    NAME_ENTRY = "name_entry"
    COUNTDOWN = "countdown"
    CAR_SELECTION = "car_selection"
    RACING = "racing"
    ROUND_RESULT = "round_result"
    FINISHED = "finished"
    EXIT_SCORE = "exit_score"


# --- Couleurs UI ---
COLOR_BG = (222, 184, 135)
COLOR_TEXT = (0, 0, 0)
COLOR_ACCENT = (139, 69, 19)
COLOR_PANEL = (222, 184, 135)
COLOR_PANEL_BORDER = (139, 69, 19)
