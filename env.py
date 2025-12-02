# env.py

import numpy as np
import gymnasium
from gymnasium import spaces
import pygame

from game import Game

from _helpers import *
from _config import (
    GAME_FPS,
    GAME_STATE_OVER
)

class DodgeEnv(gymnasium.Env):
    """
    RL environment for the dodge game compatible with OpenAI Gym and Stable Baselines3.
    """
    metadata = {'render.modes': ['human']}

    def __init__(self):
        super().__init__()
        self.game = Game()
        self.state = None
        self.done = False
        self.reward = 0
        self.info = {}
        # Define action and observation space
        self.action_space = spaces.Discrete(5)  # 5 actions: no-op, left, right, up, down
        # Example: observation is a vector of floats
        obs, _ = self.game.reset_env()
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=obs.shape, dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.done = False
        self.reward = 0
        self.state, _ = self.game.reset_env()  # Only return obs, not (obs, info)
        info = {}
        return self.state, info

    def step(self, action):
        """Take an action and return (next_state, reward, done, info)."""
        self.state, self.reward, self.done, self.info = self.game.step(action)
        terminated = self.done
        truncated = False
        return self.state, self.reward, terminated, truncated, self.info

    def render(self, mode='human'):
        """Optional: Render the game visually."""
        self.game.screen.render(self.game.all_sprites)
        self.game.clock.tick(GAME_FPS)
        pygame.display.flip()

    def close(self):
        pygame.quit()
