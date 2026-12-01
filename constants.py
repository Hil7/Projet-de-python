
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

# --- Drift ---
DRIFT_GRIP_FACTOR = 0.15   # part de l'adherence laterale conservee en drift
DRIFT_MIN_SPEED = 2.0      # vitesse mini (px/frame) pour pouvoir deraper
DRIFT_STEER_BOOST = 1.2    # train arriere qui glisse : la voiture pivote plus vite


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
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
