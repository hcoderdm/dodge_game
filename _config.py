# _config.py

import argparse
import json
import os
import pygame

_config_path = os.path.join(os.path.dirname(__file__), "_config.json")
with open(_config_path, "r") as f:
	_cfg = json.load(f)

# --- Globals ---
ASSET_SCALE = _cfg["asset_scale"]

# --- DQN ---
DQN_BATCH_SIZE = _cfg["dqn"]["batch_size"]
DQN_EPSILON_DECAY = _cfg["dqn"]["epsilon"]["decay"]
DQN_EPSILON_END = _cfg["dqn"]["epsilon"]["end"]
DQN_EPSILON_START = _cfg["dqn"]["epsilon"]["start"]
DQN_EPISODE_COUNT_DEFAULT = _cfg["dqn"]["episode_count"]["default"]
DQN_EPISODE_COUNT_TEST = _cfg["dqn"]["episode_count"]["test"]
DQN_EPISODE_COUNT_TRAIN = _cfg["dqn"]["episode_count"]["train"]
DQN_GAMMA = _cfg["dqn"]["gamma"]
DQN_HIDDEN_SIZE = _cfg["dqn"]["hidden_size"]
DQN_LEARNING_RATE = _cfg["dqn"]["learning_rate"]
DQN_MAX_STEPS = _cfg["dqn"]["max_steps"]
DQN_MEMORY_SIZE = _cfg["dqn"]["memory_size"]
DQN_REWARD_WEIGHT_CENTER_DISTANCE = _cfg["dqn"]["reward_weight"]["center_distance"]
DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE = _cfg["dqn"]["reward_weight"]["projectile_distance"]
DQN_REWARD_WEIGHT_SURVIVAL = _cfg["dqn"]["reward_weight"]["survival"]
DQN_TARGET_UPDATE_FREQUENCY = _cfg["dqn"]["target_update_frequency"]

# --- Game ---
GAME_DURATION = _cfg["game"]["duration"]
GAME_FPS = _cfg["game"]["fps"]
GAME_MODEL_OPACITY = _cfg["game"]["model_opacity"]
GAME_STATE_OVER = _cfg["game"]["state"]["over"]
GAME_STATE_RUNNING = _cfg["game"]["state"]["running"]
GAME_STATE_START = _cfg["game"]["state"]["start"]

# --- Menu ---
MENU_FONT_ANTIALIASING = _cfg["menu"]["font"]["antialiasing"]
MENU_FONT_COLOR_DARK = pygame.color.Color(_cfg["menu"]["font"]["color"]["dark"])
MENU_FONT_COLOR_LIGHT = pygame.color.Color(_cfg["menu"]["font"]["color"]["light"])
MENU_FONT_COLOR_PRIMARY = pygame.color.Color(_cfg["menu"]["font"]["color"]["primary"])
MENU_FONT_SIZE_LARGE = _cfg["menu"]["font"]["size"]["large"]
MENU_FONT_SIZE_MEDIUM = _cfg["menu"]["font"]["size"]["medium"]
MENU_FONT_SIZE_SMALL = _cfg["menu"]["font"]["size"]["medium"]
MENU_FPS = _cfg["menu"]["fps"]
MENU_SPACING = _cfg["menu"]["spacing"]

# --- Player ---
PLAYER_RECT_BODY = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["player"]["rect"]["body"]])
PLAYER_RECT_IMAGE = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["player"]["rect"]["image"]])
PLAYER_RECT_SURFACE = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["player"]["rect"]["surface"]])

# --- Projectile ---
PROJECTILE_COUNT = _cfg["projectile"]["count"]
PROJECTILE_DRAG = _cfg["projectile"]["drag"]
PROJECTILE_RECT_BODY = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["projectile"]["rect"]["body"]])
PROJECTILE_RECT_IMAGE = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["projectile"]["rect"]["image"]])
PROJECTILE_RECT_SURFACE = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["projectile"]["rect"]["surface"]])
PROJECTILE_RESTITUTION = _cfg["projectile"]["restitution"]
PROJECTILE_SPEED_MAX = _cfg["projectile"]["speed"]["max"]
PROJECTILE_SPEED_MIN = _cfg["projectile"]["speed"]["min"]

# --- Screen ---
SCREEN_ELEMENTS_PILLAR_NUM_COLUMN = _cfg["screen"]["elements"]["pillar"]["num"]["column"]
SCREEN_ELEMENTS_PILLAR_NUM_ROW = _cfg["screen"]["elements"]["pillar"]["num"]["row"]
SCREEN_ELEMENTS_PILLAR_OFFSET = tuple(_cfg["screen"]["elements"]["pillar"]["offset"])
SCREEN_ELEMENTS_PILLAR_RECT_BODY = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["screen"]["elements"]["pillar"]["rect"]["body"]])
SCREEN_ELEMENTS_PILLAR_RECT_BOTTOM = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["screen"]["elements"]["pillar"]["rect"]["bottom"]])
SCREEN_ELEMENTS_PILLAR_RECT_IMAGE = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["screen"]["elements"]["pillar"]["rect"]["image"]])
SCREEN_ELEMENTS_PILLAR_RECT_SURFACE = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["screen"]["elements"]["pillar"]["rect"]["surface"]])
SCREEN_ELEMENTS_PILLAR_RECT_TOP = pygame.rect.Rect([i * ASSET_SCALE for i in _cfg["screen"]["elements"]["pillar"]["rect"]["top"]])
SCREEN_ELEMENTS_PILLAR_SPACING = _cfg["screen"]["elements"]["pillar"]["spacing"]
SCREEN_RECT = pygame.rect.Rect(_cfg["screen"]["rect"])

# --- CLI: update projectile count in _config.json ---
if __name__ == "__main__":
	"""
	CLI utility for updating selected config values in _config.json.

	Usage:
		python _config.py --projectile-count N
		python _config.py --model-opacity N
		python _config.py --projectile-count N --model-opacity M

	Options:
		--projectile-count N   Set projectile count in _config.json
		--model-opacity N      Set game.model_opacity in _config.json

	Both options can be used together. The script will print a confirmation for each value updated.
	"""
	parser = argparse.ArgumentParser(description="Update config values in _config.json")
	parser.add_argument("--projectile-count", type=int, help="Set projectile count in _config.json")
	parser.add_argument("--model-opacity", type=int, help="Set game.model_opacity in _config.json")
	args = parser.parse_args()
	updated = False

	# Load config file
	with open(_config_path, "r") as f:
		config_data = json.load(f)

	# Update projectile count if specified
	if args.projectile_count is not None:
		config_data["projectile"]["count"] = args.projectile_count
		print(f"Set projectile count to {args.projectile_count} in _config.json")
		updated = True

	# Update model opacity if specified
	if args.model_opacity is not None:
		config_data["game"]["model_opacity"] = args.model_opacity
		print(f"Set model opacity to {args.model_opacity} in _config.json")
		updated = True

	# Save changes if any updates were made
	if updated:
		with open(_config_path, "w") as f:
			json.dump(config_data, f, indent=4)
