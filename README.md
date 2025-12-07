# To Dodge: A CS50 Final Project

![Alt text](assets/start_menu.png)

A small grid-based game where a human player and an optional AI (DQN) try to avoid (dodge) a barrage of bouncing projectiles, maximizing survival statistics within a limited timeframe.

**Key files:** `main.py`, `game.py`, `dqn.py`, `player.py`, `projectile.py`, `screen.py`, `menu.py`, `_config.py`

**Assets:** media and sprite images live in the `assets/` folder. Trained models are in `models/`.

**Features**

- Human vs. model agents running side-by-side in the same world.

- Pixel-art semi-top-down visuals with pre-computed shadows for added depth.

- Gym-compatible `ModelGameHandler` for training/testing with a DQN in `dqn.py`.

- Simple HUD with attempt statistics and a countdown timer.

**Dependencies**

- Python 3.10+ (3.11 recommended)
- `pygame`
- `numpy`
- `torch` (only required for training/testing/using a model)
- `gymnasium`

Install dependencies (recommended in a virtualenv):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install pygame numpy gymnasium
# If you plan to train/use models:
pip install torch
```

Running the game
----------------

![Alt text](assets/game_running.png)

- Play locally (human player + model agent). By default the model agent acts randomly unless you provide a `.pt` model file.

```bash
python main.py
```

- Provide a model for the model agent (path to a `.pt` file):

```bash
python main.py --model models/dqn_20251207_110251-1000.pt
```

- Default model selection: if you pass `--model` with no path, `main.py` will choose a built-in default model based on the configured `PROJECTILE_COUNT`:
	- `PROJECTILE_COUNT == 1`: `models/dqn_20251207_110251-1000.pt`
	- `PROJECTILE_COUNT == 2`: `models/dqn_20251207_111256-1000.pt`
	- `PROJECTILE_COUNT == 3`: `models/dqn_20251207_111658-1000.pt`
	- `PROJECTILE_COUNT == 4`: `models/dqn_20251207_111818-1000.pt`
	- If `PROJECTILE_COUNT` is not one of (1,2,3,4), `--model` without a path will raise an error and you must supply a path.

Controls (human):
- [Return] ([Enter]): start the game loop
- Arrow keys: move the human player.
- [r]: Reset the game.

Running training / tests / visualization

`dqn.py` implements training, testing and visualization. The CLI currently requires `--episodes` for `--train` and `--test`.

Examples:

```bash
# Train for 1000 episodes (saves a .pt file to models/) requires --episodes
python dqn.py --train --episodes 1000

# Test a trained model (use --model or it will pick the most recent in models/) -- requires --episodes
python dqn.py --test --model models/dqn_20251207_110251-1000.pt --episodes 100

# Show a trained model in real time (visualize)
python dqn.py --show --model models/dqn_20251207_110251-1000.pt
```

Notes:
- Training/testing requires `torch`. Training may use CPU or GPU depending on your PyTorch install.
- `dqn.py` will use the most-recent model in `models/` if you omit `--model` for `--test`/`--show`.
- For `--train` and `--test`, `--episodes` is required by the current CLI.
- Saved models are PyTorch `state_dict` files with a `.pt` extension and are stored in `models/`.

Project layout
- `main.py` - launcher and main game loop
- `game.py` - game logic, reward/observation functions, `HumanGameHandler` and `ModelGameHandler`
- `dqn.py` - DQN implementation, training/testing CLI
- `player.py` - `Player` sprite and grid mapping
- `projectile.py` - projectile sprite logic and bounce/acceleration
- `screen.py` - screen, pillar/grid layout, HUD elements
- `menu.py` - menus (start, load, game over)
- `_config.json` / `_config.py` - configurable constants for tuning
- `_helpers.py` - small helper utilities (e.g. `create_mask` for assets)

Assets & models
- `assets/` - images and fonts used by the game
- `models/` - trained DQN models (example files included; filenames follow `dqn_YYYYMMDD_HHMMSS-<episodes>.pt`)

**Additional Notes**

- Many image loads fall back to a magenta box if the asset is missing; ensure the files in `assets/` are present for best visuals.
- Tweak gameplay, reward weights, and DQN hyperparameters via `_config.json`.

Credits & Resources
---

This project would not have been made possible without the help of the following:

- Gymnasium documentation ([source](https://gymnasium.farama.org/index.html))
- Pygame documentation ([source](https://www.pygame.org/news))
- Pixel art assets by Cainos on itch.io ([source](https://cainos.itch.io/pixel-art-top-down-basic))

This project was created for the Harvard University course COMPSCI 50 (commonly referred to as CS50).