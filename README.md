# To Dodge?: A CS50 Final Project

![The game's title: To Dodge?](assets/start_menu.png)

A small grid-based game where a human player and an optional AI (DQN) try to avoid (dodge) a barrage of bouncing projectiles, maximizing survival statistics within a limited timeframe.

For a video overview of this project, visit the following link: https://www.youtube.com/watch?v=lMNeqxJij8I

**Key files:** `main.py`, `game.py`, `dqn.py`, `player.py`, `projectile.py`, `screen.py`, `menu.py`, `_config.py`

**Assets:** media and sprite images live in the `assets/` folder. Trained models are in `models/`.

**Features**

- Human vs. model agents running side-by-side in the same game environment.

- Gym-compatible `ModelGameHandler` for training/testing with a DQN in `dqn.py`.

- Statistics overlay with attempt statistics and a countdown timer.

- Customizable `_config.json` configuration file. 

- Pixel-art semi-top-down visuals with pre-computed shadows for added depth.

Installation
---

This project must be installed and run locally on a machine. It is recommended to use a Python virtual environment to avoid conflicts with other projects.

Note that this project requires Python 3.10 or newer (3.11+ recommended). It was written using Python 3.14.0.

1. (Recommended) Create and activate a virtual environment:

	```bash
	python -m venv .venv
	source .venv/bin/activate
	```

2. Install all required packages using the provided `requirements.txt`:

	```bash
	pip install -r requirements.txt
	```

3. Test run the game:

	```bash
	python main.py --model
	```

Alternatively, if using VSCode by Microsoft, create a virtual environment with CMD+SHIFT+P, search for "Create Environment", select "Venv", select a Python interpreter path (3.10+), check `requirements.txt` as a dependency to install, and press "OK".

For training, testing, or visualizing the DQN agent, see the CLI instructions further below.

Running the game
---

![The game mid-run](assets/game_running.png)

**Run without a model**

To play the game without loading a model, enter the following. Although the model agent will still appear, it will act at random.

```bash
python main.py
```

**Run with a model**

To play the game against a trained model, one method is to provide a model path in the command. This must be a path to a `.pt` file.

```bash
python main.py --model models/dqn_20251207_145714-1000.pt
```

For best practice, it is recommended that the `_config.json` file used in the model's training directly match the version of `_config.json` used when playing against the model.
- In reality, changing parameters such as `GAME_FPS` will not have an effect on the model, but some parameters such as `PROJECTILE_COUNT` will. If there is an issue loading the model, retrain on the current JSON values.

**Run with an included model**

If `--model` is passed with no path, `main.py` will choose a built-in default model based on the configured `PROJECTILE_COUNT`:

```bash
python main.py --model
```

	- If PROJECTILE_COUNT is 1, uses models/dqn_20251207_145714-1000.pt
	- If PROJECTILE_COUNT is 2, uses models/dqn_20251207_145834-1000.pt
	- If PROJECTILE_COUNT is 3, uses models/dqn_20251207_150021-1000.pt
	- If PROJECTILE_COUNT is 4, uses models/dqn_20251207_150247-1000.pt

If `PROJECTILE_COUNT` is not one of (1,2,3,4), `--model` without a path will raise an error.

**Train/Test a model**

Capabilities for model training/testing are implemented within `dqn.py`. For more information, see the docstring on that file and/or read `DESIGN.md`.

```bash
# Train for 1000 episodes (saves a .pt file to models/)
python dqn.py --train --episodes 1000

# Test a trained model (use --model or it will pick the most recent in models/)
python dqn.py --test --model models/dqn_20251207_145714-1000.pt --episodes 100
```

**Controls (human):**

Controls for the human player within the game are stated within the menus, but for reference are listed below.

- `[Return]`: start the game loop

- Arrow keys: move the human player.

- `[r]`: Reset the game.

**Additional Notes:**

- Training/testing requires `torch`. Training may use CPU or GPU depending on your PyTorch install.

- `dqn.py` will use the most-recent model in `models/` if you omit `--model` for `--test`/`--show`.

- For `--train` and `--test`, `--episodes` is required by the current CLI.

- Saved models are PyTorch `state_dict` files with a `.pt` extension and are stored in `models/`.

Project layout
---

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

Additional Notes

- Many image loads fall back to a magenta box if the asset is missing; ensure the files in `assets/` are present for best visuals.
- Tweak gameplay, reward weights, and DQN hyperparameters via `_config.json`.

Credits & Resources
---

This project would not have been made possible without the help of the following:

- Gymnasium documentation ([source](https://gymnasium.farama.org/index.html))
- Pygame documentation ([source](https://www.pygame.org/news))
- Pixel art assets by Cainos on itch.io ([source](https://cainos.itch.io/pixel-art-top-down-basic))

This project was created for the Harvard University course COMPSCI 50 (commonly referred to as CS50).

Project authored by D. Mir. '29

Sunday, December 7, 2025