Project Design and Implementation
---

This document provides a technical tour of the `to_dodge` project: how the game is structured, how the DQN agent is implemented and trained, and the motivations behind key design decisions.

**High-level architecture**

The project is a small grid-based dodging game with two parallel handlers: a human-controlled handler and an optional model-controlled handler. The primary modules are:

- `main.py`: program entry point and main loop. It creates the `Screen`, `HumanGameHandler`, and `ModelGameHandler` instances and coordinates the update/render cycle.

- `screen.py`: UI and scene elements (pillars grid, real-time statistics, a countdown timer) and a `Screen` object that owns the display surface and calls element update/render.

- `game.py`: core game logic. Contains `GameHandler` (base), `HumanGameHandler`, and `ModelGameHandler` (Gym-compatible wrapper). `GameHandler` owns sprites (player and projectiles) and implements observation, reward, and step semantics.

- `dqn.py`: DQN implementation for model and command-line interface for training, testing, and visualizing trained agents.

These components intentionally separate responsibilities: `Screen` handles visuals and HUD; `GameHandler` encapsulates gameplay rules and physics; `dqn.py` handles the learning algorithm. This separation keeps the game loop and rendering decoupled from learning/training logic so the same environment is usable both in real-time visualization and headless training runs.

**Game loop & interaction flow**

`main.py` performs the standard Pygame loop: poll events, check timers or exit conditions, call `update` on the `Screen` and both handlers, render everything, then flip the display and tick to `GAME_FPS`. The specific update/render ordering is deliberate:

- `screen.update(events)` updates HUD timers and grid element positions first so the HUD reflects the most recent state.

- `human_game.update(events)` processes player input and advances the human-controlled world.

- `model_game.update(events)` advances the autonomous model-controlled world (the handler itself chooses actions internally).

- `screen.render()` and then each handler's `render` draw the scene and sprites onto the same surface.

Both `HumanGameHandler` and `ModelGameHandler` subclass `GameHandler` and share the sprite group semantics. `GameHandler` constructs a `pygame.sprite.Group()` with a `Player` and `PROJECTILE_COUNT` `Projectile` instances. It implements three functions that are central to RL integration:

- `observation_function()`: returns a normalized numpy array encoding the player position and projectile positions/velocities. Normalizing by screen dimensions keeps observations scale-invariant across different window sizes.

- `reward_function()`: computes a weighted reward combining distance-to-center, average projectile distance, and a survival reward. Collisions are strongly penalized (hard negative reward) to make death unmistakably bad during training.

- `step(action)`: applies an action to the player, updates all sprites, tests collision and returns `(observation, reward, done, info)` compatible with Gym-like expectations.

`HumanGameHandler.update(events)` maps keyboard events to discrete actions and uses `step` to advance the world. If a collision ends the episode, it automatically resets the handler unless the player holds left shift (which will ghost the player and avoid the collision). `ModelGameHandler` is a thin Gym-compatible wrapper: it implements `reset`, `step` (returning terminated/truncated flags), and an internal `_update` method that selects an action, advances the environment, and resets on terminal states.

The `ModelGameHandler` optionally loads a trained PyTorch model (a `DQN` network) and uses it to select greedy actions via `select_action(..., epsilon=0.0, ...)`. When no policy is loaded the handler chooses actions uniformly at random. For visuals, sprites in the model world are rendered with reduced opacity (`GAME_MODEL_OPACITY`) so the human and model runs are easy to compare side-by-side.

**Observation and action design choices**

Observations are flattened vectors that include normalized player x/y and, for each projectile, normalized x/y and x/y velocity. Normalization uses the current `globals.screen_rect` which allows training and inference to remain consistent as the window size changes. Velocities are also divided by screen width/height so their dynamic range is comparable to positions.

The action space is discrete with 5 actions: no-op and four directional moves (left/right/up/down). This discrete mapping keeps the DQN design simple for grid-like movement and aligns with the human control scheme.

**Exact observation layout (current implementation)**

- Player: `[player_x_norm, player_y_norm]` (normalized by screen width/height)

- For each projectile (order is the sprite group's iteration order):
	`[proj_x_norm, proj_y_norm, proj_vx_norm, proj_vy_norm]` (positions normalized by screen width/height; velocities normalized by screen width/height)

The observation vector length therefore equals `2 + PROJECTILE_COUNT * 4`. `ModelGameHandler` constructs the `observation_space` at reset using `observation_function()` so the shape matches the configured `PROJECTILE_COUNT`.

**DQN model and training**

The `dqn.py` module implements a standard Deep Q-Network training pipeline with the following components:

- `DQN` neural network: a feed-forward MLP with several hidden layers (`DQN_HIDDEN_SIZE`) and ReLU nonlinearities, mapping from observation vector to Q-values for each discrete action. MLPs are appropriate because the observation vector is relatively small and low-dimensional (positions + velocities) so convolution models are unnecessary.

- `ReplayBuffer`: a FIFO buffer storing transitions `(state, action, reward, next_state, done)` to decorrelate samples and stabilize training.

- Epsilon-greedy policy: `select_action` chooses a random action with probability `epsilon` and the greedy action (argmax Q) otherwise. During training epsilon decays linearly from `DQN_EPSILON_START` to `DQN_EPSILON_END`.

- Double DQN-style target: when computing the TD target it uses `policy_net` to select the best next action and `target_net` to evaluate that action's Q-value (reduces overestimation bias).

- Target network: training keeps a separate `target_net` whose weights are periodically synchronized from the `policy_net` every `DQN_TARGET_UPDATE_FREQUENCY` steps. This reduces oscillations and stabilizes TD target estimates.

- Loss and optimization: MSE loss between the predicted Q(s,a) and TD target computed as r + gamma * max_a' Q_target(s', a') for non-terminal next states. Optimization uses Adam with `DQN_LEARNING_RATE`.

Key hyperparameters (from `_config.json` / `_config.py`):

- `DQN_BATCH_SIZE`: 64
- `DQN_EPSILON_START`: 1.0
- `DQN_EPSILON_END`: 0.05
- `DQN_EPSILON_DECAY`: 0.8 (interpreted in code as fraction of episodes over which epsilon decays)
- `DQN_EPISODE_COUNT_TRAIN`: 500 (default training episodes in config)
- `DQN_GAMMA`: 0.99
- `DQN_HIDDEN_SIZE`: 128
- `DQN_LEARNING_RATE`: 0.001
- `DQN_MAX_STEPS`: 500
- `DQN_MEMORY_SIZE`: 10000
- `DQN_TARGET_UPDATE_FREQUENCY`: 1000

Reward shaping (from `game.py` and `_config.json`):
- `DQN_REWARD_WEIGHT_CENTER_DISTANCE`: 1.0
- `DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE`: 2.0
- `DQN_REWARD_WEIGHT_SURVIVAL`: 0.0

Note: collisions are given a strong terminal penalty of `-100` in `GameHandler.step`.

Training proceeds episode-by-episode: the agent interacts with the `ModelGameHandler` environment, stores transitions, and when the replay buffer has at least `DQN_BATCH_SIZE` samples it performs gradient steps using random minibatches. Episodes are truncated after `DQN_MAX_STEPS` to avoid extremely long runs. Models are serialized with `torch.save(policy_net.state_dict(), path)` into the `models/` directory with a timestamp and episode count in the filename.

**Design rationale for DQN choices**

- MLP instead of CNN: observations are explicit, structured state vectors (positions/velocities) so dense networks are worthwhile and sufficient.

- Replay buffer + target network: standard stability techniques for value-based RL algorithms; they reduce correlation and oscillation in bootstrapped targets.

- Strong negative collision penalty: provides a clear training signal distinguishing survival from death, which accelerates learning in sparse-death domains.

- Normalization: keeping values in roughly the same numeric range (0..1) aids optimizer stability and faster convergence.

**Why separate human/model handlers and a shared `GameHandler` base?**

Separation provides a clean contract: `GameHandler` contains the deterministic rules of the world; subclasses merely provide different input sources (human key events vs. model actions).

**Practical notes**

- Observation scope: The current observation vector includes all projectiles. If `PROJECTILE_COUNT` varies, the observation size changes accordingly; this is handled by `ModelGameHandler` by querying `observation_function()` at reset to construct the Gym `Box` shape.

- Tunable hyperparameters: the files `_config.json` and `_config.py` provide all shared constants for the project. The truth source JSON file is loaded by `_config.py`, which exposes the values as Python variables.

- Shared Globals: the `_globals.py` module holds a mutable global state shared across modules with information such as the current game state, screen size, and timing. This enables coordination between different parts of the game loop and handlers, especially for tracking statistics.

- Reward shaping: The current reward function combines center attraction and projectile avoidance plus a survival bonus. It avoids an observed problem where the model would perpetually hug a corner position.
