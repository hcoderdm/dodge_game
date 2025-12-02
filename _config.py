# config.py

import json
import os
import pygame


_config_path = os.path.join(os.path.dirname(__file__), "_config.json")
with open(_config_path, "r") as f:
	_cfg = json.load(f)

# --- DQN ---
DQN_BATCH_SIZE = _cfg["dqn"]["batch_size"]
DQN_EPSILON_START = _cfg["dqn"]["epsilon"]["start"]
DQN_EPSILON_END = _cfg["dqn"]["epsilon"]["end"]
DQN_EPSILON_DECAY = _cfg["dqn"]["epsilon"]["decay"]
DQN_EPISODE_COUNT_DEFAULT = _cfg["dqn"]["episode_count"]["default"]
DQN_EPISODE_COUNT_TRAIN = _cfg["dqn"]["episode_count"]["train"]
DQN_EPISODE_COUNT_TEST = _cfg["dqn"]["episode_count"]["test"]
DQN_GAMMA = _cfg["dqn"]["gamma"]
DQN_HIDDEN_SIZE = _cfg["dqn"]["hidden_size"]
DQN_LEARNING_RATE = _cfg["dqn"]["learning_rate"]
DQN_MAX_STEPS = _cfg["dqn"]["max_steps"]
DQN_MEMORY_SIZE = _cfg["dqn"]["memory_size"]
DQN_REWARD_WEIGHT_CENTER_DISTANCE = _cfg["dqn"]["reward_weight"]["center_distance"]
DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE = _cfg["dqn"]["reward_weight"]["projectile_distance"]
DQN_REWARD_WEIGHT_SURVIVAL = _cfg["dqn"]["reward_weight"]["survival"]
DQN_TARGET_UPDATE = _cfg["dqn"]["target_update"]


# --- Game ---
GAME_FPS = _cfg["game"]["fps"]
GAME_SCALE = _cfg["game"]["scale"]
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
MENU_ANTIALIASING = _cfg["menu"]["antialiasing"]
MENU_FPS = _cfg["menu"]["fps"]

# --- Player ---
PLAYER_RECT_BODY = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["player"]["rect"]["body"]])
PLAYER_RECT_IMAGE = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["player"]["rect"]["image"]])
PLAYER_RECT_SURFACE = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["player"]["rect"]["surface"]])

# --- Projectile ---
PROJECTILE_COLOR = tuple(_cfg["projectile"]["color"])
PROJECTILE_COUNT = _cfg["projectile"]["count"]
PROJECTILE_DRAG = _cfg["projectile"]["drag"]
PROJECTILE_RADIUS = _cfg["projectile"]["radius"]
PROJECTILE_RECT_BODY = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["projectile"]["rect"]["body"]])
PROJECTILE_RECT_IMAGE = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["projectile"]["rect"]["image"]])
PROJECTILE_RECT_SURFACE = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["projectile"]["rect"]["surface"]])
PROJECTILE_RESTITUTION = _cfg["projectile"]["restitution"]
PROJECTILE_SPEED_MIN = _cfg["projectile"]["speed"]["min"]
PROJECTILE_SPEED_MAX = _cfg["projectile"]["speed"]["max"]

# --- Screen ---
SCREEN_INIT_RECT = _cfg["screen"]["init_rect"]
HUD_COLOR_LABEL = tuple(_cfg["screen"]["hud"]["color"]["label"])
HUD_COLOR_VALUE = tuple(_cfg["screen"]["hud"]["color"]["value"])
HUD_SPACING = _cfg["screen"]["hud"]["spacing"]
SCREEN_PILLAR_INIT_RECT = _cfg["screen"]["pillar"]["init_rect"]
SCREEN_PILLAR_TARGET = _cfg["screen"]["pillar"]["target"]

PILLAR_RECT_BODY = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["screen"]["pillar"]["rect"]["body"]])
PILLAR_RECT_BOTTOM = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["screen"]["pillar"]["rect"]["bottom"]])
PILLAR_RECT_IMAGE = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["screen"]["pillar"]["rect"]["image"]])
PILLAR_RECT_SURFACE = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["screen"]["pillar"]["rect"]["surface"]])
PILLAR_RECT_TOP = pygame.rect.Rect([i * GAME_SCALE for i in _cfg["screen"]["pillar"]["rect"]["top"]])
PILLAR_NUM_ROW =  _cfg["screen"]["pillar"]["num"]["row"]
PILLAR_NUM_COLUMN =  _cfg["screen"]["pillar"]["num"]["column"]
PILLAR_SPACING = _cfg["screen"]["pillar"]["spacing"]
