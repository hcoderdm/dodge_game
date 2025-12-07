# game.py

import gymnasium
import numpy as np
import pygame
import random

from dqn import select_action
from player import Player
from projectile import Projectile

from _config import (
    DQN_REWARD_WEIGHT_CENTER_DISTANCE,
    DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE,
    DQN_REWARD_WEIGHT_SURVIVAL,
    GAME_MODEL_OPACITY,
    GAME_STATE_RUNNING,
    SCREEN_ELEMENTS_PILLAR_RECT_TOP,
    SCREEN_ELEMENTS_PILLAR_SPACING,
    SCREEN_ELEMENTS_PILLAR_NUM_COLUMN,
    SCREEN_ELEMENTS_PILLAR_NUM_ROW,
    PROJECTILE_COUNT
)
from _globals import globals


class GameHandler:
    """
    Docstring for GameHandler
    """

    def __init__(self, player_key: str | None = None):
        """
        Initialize the GameHandler with a player and projectiles.
        
        :param player_key: Key representing the player type (must be in globals.player_keys)
        :type player_key: str | None
        """
        # Validate provided arguments
        if not player_key in globals.player_keys:
            raise ValueError(f"--player key must be represented in globals.player_keys, got: {player_key}")

        self.player_key = player_key

        # Create sprites for that player's version of the game
        self.all_sprites = pygame.sprite.Group()
        self.player = Player()
        self.all_sprites.add(self.player)
        for _ in range(PROJECTILE_COUNT):
            self.all_sprites.add(Projectile(self.player))

    def reset(self) -> tuple[np.ndarray, None]:
        """
        Reset the game state and all sprites. Records statistics for the latest game attempt.
        
        :return: Observation array and None (for compatibility)
        :rtype: tuple[np.ndarray, None]
        """
        # Record statistics for latest game for player
        if globals.state == GAME_STATE_RUNNING:
            globals.times[self.player_key].append(globals.get_attempt_start(self.player_key))
        else:
            globals.times[self.player_key] = []

        # Reset sprites
        for sprite in self.all_sprites:
            sprite.reset()

    def observation_function(self) -> np.ndarray:
        """
        Returns a numpy array representing the current game state for RL agent.
        
        :return: Observation array of normalized positions and velocities
        :rtype: np.ndarray
        """
        observation = []

        # Values provided as input to the neural network
        for sprite in self.all_sprites:
            if isinstance(sprite, Player):
                observation.extend([
                    sprite.position.x / globals.screen_rect.width, 
                    sprite.position.y / globals.screen_rect.height
                ])
            if isinstance(sprite, Projectile):
                observation.extend([
                    sprite.position.x / globals.screen_rect.width,
                    sprite.position.y / globals.screen_rect.height,
                    sprite.velocity.x / globals.screen_rect.width,
                    sprite.velocity.y / globals.screen_rect.height
                    # sprite.acceleration.x / globals.screen_rect.width,
                    # sprite.acceleration.y / globals.screen_rect.height
                ])
        
        return np.array(observation, dtype=np.float32)

    def reward_function(self) -> float:
        """
        Computes the reward based on the sum of distances between the player and all projectiles.
        Larger distance yields higher reward. Penalizes collision strongly.
        
        :return: Weighted reward value
        :rtype: float
        """
        screen_size = np.array(globals.screen_rect.size)
        screen_diagonal_length = np.sqrt((screen_size ** 2).sum())
        screen_center = np.array(screen_size / 2.0)
        player_pos = np.array(self.player.rect.center)

        # --- Incentive for being near the center square ---

        grid_dim = np.array([
            SCREEN_ELEMENTS_PILLAR_NUM_COLUMN * SCREEN_ELEMENTS_PILLAR_RECT_TOP.width + (SCREEN_ELEMENTS_PILLAR_NUM_COLUMN - 1) * SCREEN_ELEMENTS_PILLAR_SPACING,
            SCREEN_ELEMENTS_PILLAR_NUM_COLUMN * SCREEN_ELEMENTS_PILLAR_RECT_TOP.height + (SCREEN_ELEMENTS_PILLAR_NUM_ROW - 1) * SCREEN_ELEMENTS_PILLAR_SPACING
        ])
        center_dist = (np.abs(player_pos - screen_center) * grid_dim).sum()
        norm_center_dist = max(1 - (center_dist / np.prod(grid_dim)), 0.0)

        # --- Incentive for avoiding projectiles ---

        total_projectile_dist = 0.0
        num_projectiles = 0
        for sprite in self.all_sprites:
            if isinstance(sprite, Projectile):
                projectile_position = np.array(sprite.rect.center)
                projectile_dist = np.linalg.norm(player_pos - projectile_position)
                total_projectile_dist += projectile_dist
                num_projectiles += 1

        avg_projectile_dist = total_projectile_dist / max(1, num_projectiles)
        norm_avg_projectile_dist = np.clip(avg_projectile_dist / screen_diagonal_length, 0.0, 1.0)

        # Combine and weight rewards
        weighted_reward = (
            norm_center_dist * DQN_REWARD_WEIGHT_CENTER_DISTANCE + 
            norm_avg_projectile_dist * DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE + 
            1 * DQN_REWARD_WEIGHT_SURVIVAL
        ) / (
            DQN_REWARD_WEIGHT_CENTER_DISTANCE + 
            DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE + 
            DQN_REWARD_WEIGHT_SURVIVAL
        )

        return weighted_reward

    def step(self, action: int) -> tuple[np.ndarray, float, bool, dict]:
        """
        Applies an action, updates the game, and returns (obs, reward, done, info).
        Reward is based on the average distance between player and all projectiles.
        
        :param action: Action to apply to the player
        :type action: int
        :return: Observation, reward, done flag, and info dict
        :rtype: tuple[np.ndarray, float, bool, dict]
        """
        # Map action to player movement
        self.player.act(action)

        # Update projectiles with player as target
        for sprite in self.all_sprites:
            if isinstance(sprite, Player):
                sprite.update([])
            if isinstance(sprite, Projectile):
                sprite.update([])

        # Check collisions
        done = False
        for sprite in self.all_sprites:
            if isinstance(sprite, Projectile):
                if sprite.rect.colliderect(sprite.target):
                    done = True
                    break

        # Reward: weighted reward function if alive, -100 if collision
        if not done:
            reward = self.reward_function()
        else:
            reward = -100

        observation = self.observation_function()
        information = {}

        return observation, reward, done, information
    
    def update(self, events: list[pygame.Event]):
        """
        Update the game state based on incoming events. (Base handler does nothing.)
        
        :param events: List of pygame events
        :type events: list[pygame.Event]
        """
        pass

    def render(self, surface: pygame.surface.Surface):
        """
        Render all sprites to the given surface.
        
        :param surface: Pygame surface to draw sprites on
        :type surface: pygame.surface.Surface
        """
        self.all_sprites.draw(surface)


class HumanGameHandler(GameHandler):
    """
    
    """
    def __init__(self):
        """
        Initialize HumanGameHandler for human-controlled gameplay.
        """
        super().__init__("human")

    def update(self, events: list[pygame.Event]):
        """
        Update the game state based on human input events. Maps key presses to actions and handles pause/game over.
        
        :param events: List of pygame events
        :type events: list[pygame.Event]
        """
        # Check keyboard input and map to human player actions
        action = 0
        for event in events:
            if event.type == pygame.KEYDOWN:
                match event.key:
                    case pygame.K_LEFT:
                        action = 1
                    case pygame.K_RIGHT:
                        action = 2
                    case pygame.K_UP:
                        action = 3
                    case pygame.K_DOWN:
                        action = 4

        _, _, done, _ = self.step(action)

        # Only reset if not holding shift
        if done and not pygame.key.get_pressed()[pygame.K_LSHIFT]:
            self.reset()


class ModelGameHandler(GameHandler, gymnasium.Env):
    """
    ModelGame implements the Gym `Env` interface by reusing `Game` logic.
    It can optionally load a trained model to select actions automatically.

    """
    def __init__(self, model_path: str | None = None):
        """
        Initialize ModelGameHandler for model-controlled gameplay. Optionally loads a trained model.
        
        :param model_path: Path to trained model file (optional)
        :type model_path: str | None
        """
        super().__init__("model")

        # Adjust `image` attribute and adjust to 50% alpha
        for sprite in list(self.all_sprites):
            image = getattr(sprite, "image", None)
            if image is not None:
                image_copy = image.copy()
                image_copy.set_alpha(GAME_MODEL_OPACITY)
                sprite.image = image_copy

        # Gymnasium env attributes
        self.action_space = gymnasium.spaces.Discrete(5)

        # Initialize game state and observation space
        obs, _ = self.reset()
        self.observation_space = gymnasium.spaces.Box(low=-np.inf, high=np.inf, shape=obs.shape, dtype=np.float32)

        # Optional model for autonomous play
        self.policy_net = None
        self.obs_dim = self.observation_space.shape[0]
        self.act_dim = self.action_space.n

        # Load model lazily if provided
        if model_path is not None:
            try:
                import torch
                from dqn import DQN
                self.policy_net = DQN(self.obs_dim, self.act_dim)
                self.policy_net.load_state_dict(torch.load(model_path))
                self.policy_net.eval()
                self.state, _ = self.reset() # initial state
                self.done = False
            except Exception:
                # If model loading fails, leave policy_net as None
                print(f"Policy net not loaded for model_path value, got: {model_path}")
                self.policy_net = None

    def reset(self, seed: int | None = None, options: dict | None = None) -> tuple[np.ndarray, dict]:
        """
        Reset the environment and return initial observation and info dict (Gymnasium API).
        
        :param seed: Optional random seed
        :type seed: int | None
        :param options: Optional environment options
        :type options: dict | None
        :return: Observation and info dict
        :rtype: tuple[np.ndarray, dict]
        """
        if not seed is None:
            random.seed(seed)
        super().reset()
        self.done = False
        self.reward = 0
        obs, _ = self.observation_function(), {}
        self.state = obs
        return obs, {}
    
    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict]:
        """
        Take a step in the environment using the given action (Gymnasium API).
        
        :param action: Action to apply
        :type action: int
        :return: Observation, reward, terminated, truncated, info
        :rtype: tuple[np.ndarray, float, bool, bool, dict]
        """
        observation, reward, done, info = super().step(action)
        self.state = observation
        self.done = done
        terminated = done
        truncated = False
        return observation, reward, terminated, truncated, info

    def close(self):
        """
        Close the environment and clean up resources.
        """
        try:
            pygame.quit()
        except Exception:
            pass

    def _update(self) -> int:
        """
        Choose an action using the current policy (greedy if model is loaded, else random),
        advance the environment one step, and reset if the episode terminates.
        
        :return: Action taken
        :rtype: int
        """
        if self.policy_net is not None:
            action = select_action(self.state, self.policy_net, 0.0, self.act_dim)
        else:
            action = random.randrange(self.act_dim)

        observation, reward, terminated, truncated, info = self.step(action)
        done = terminated or truncated
        self.state = observation
        if done:
            self.reset()

        return action

    def update(self, events: list[pygame.Event]):
        """
        Called from main loop; events parameter kept for compatibility.
        Delegates to `_update` to perform autonomous action selection.
        
        :param events: List of pygame events (ignored)
        :type events: list[pygame.Event]
        """
        self._update()
