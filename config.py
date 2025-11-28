# config.py

# Loads configuration from config.json
import json
import os

# config.py
# Loads configuration from config.json (lowercase, nested format)
import json
import os

_config_path = os.path.join(os.path.dirname(__file__), "config.json")
with open(_config_path, "r") as f:
	_cfg = json.load(f)


# --- Game ---
GAME_FPS = _cfg["game"]["fps"]
GAME_STATE_OVER = _cfg["game"]["state"]["over"]
GAME_STATE_PAUSED = _cfg["game"]["state"]["paused"]
GAME_STATE_RUNNING = _cfg["game"]["state"]["running"]
GAME_STATE_START = _cfg["game"]["state"]["start"]

# --- Grid ---
GRID_COLUMN_COUNT = _cfg["grid"]["column_count"]
GRID_ROW_COUNT = _cfg["grid"]["row_count"]
GRID_SQUARE_COLOR = tuple(_cfg["grid"]["square"]["color"])
GRID_SQUARE_SIZE = _cfg["grid"]["square"]["size"]
GRID_SQUARE_SPACING = _cfg["grid"]["square"]["spacing"]

# --- Menu ---
MENU_FPS = _cfg["menu"]["fps"]

# --- Player ---
PLAYER_SIZE = _cfg["player"]["size"]

# --- Projectile ---
PROJECTILE_COLOR = tuple(_cfg["projectile"]["color"])
PROJECTILE_COUNT = _cfg["projectile"]["count"]
PROJECTILE_DRAG = _cfg["projectile"]["drag"]
PROJECTILE_RADIUS = _cfg["projectile"]["radius"]
PROJECTILE_RESTITUTION = _cfg["projectile"]["restitution"]
PROJECTILE_SPEED_MIN = _cfg["projectile"]["speed"]["min"]
PROJECTILE_SPEED_MAX = _cfg["projectile"]["speed"]["max"]

# --- Screen ---
SCREEN_HEIGHT = _cfg["screen"]["height"]
SCREEN_WIDTH = _cfg["screen"]["width"]
