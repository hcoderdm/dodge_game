"""
env.py

"""
import gymnasium as gym
import numpy as np
from gymnasium import spaces

from player import Player
from projectile import Projectile
from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GRID_COLUMN_COUNT,
    GRID_ROW_COUNT,
    PROJECTILE_COUNT
)


class ToDodgeEnv(gym.Env):
    """
    Gym-compatible environment wrapper around the To Dodge game logic.

    Observation (np.float32 vector):
      - player grid x,y normalized to [-1,1]
      - for each projectile (max_projectiles): x,y normalized to [-1,1], vx, vy (tanh-scaled)

    Action space: Discrete(5): 0 noop, 1 left, 2 right, 3 up, 4 down

    This env runs headless (no rendering) and is suitable for PyTorch training.
    """

    def __init__(self, max_steps=1000, max_speed_clip=50.0):
        super().__init__()
        self.max_steps = max_steps
        self.max_speed_clip = max_speed_clip

        # action: noop, left, right, up, down
        self.action_space = spaces.Discrete(5)

        obs_len = 2 + PROJECTILE_COUNT * 4
        self.observation_space = spaces.Box(low=-1.0, high=1.0, shape=(obs_len,), dtype=np.float32)

        self.player = None
        self.projectiles = []
        self.step_count = 0

    def reset(self):
        self.player = Player(0, 0)
        # initial few projectiles
        self.projectiles = [Projectile() for _ in range(2)]
        self.step_count = 0
        return self._get_obs()

    def step(self, action):
        # apply action to player
        if action == 1:
            self.player.move_left()
        elif action == 2:
            self.player.move_right()
        elif action == 3:
            self.player.move_up()
        elif action == 4:
            self.player.move_down()

        # update projectiles
        for p in self.projectiles:
            p.update([])

        self.step_count += 1

        obs = self._get_obs()
        # Game logic (collision, state, reward) should be handled in Game
        info = {}
        return obs, 0.0, False, info

    def _get_obs(self):
        # player grid pos normalized to [-1,1]
        px = (self.player.grid_pos.x / max(1, GRID_COLUMN_COUNT - 1)) * 2.0 - 1.0
        py = (self.player.grid_pos.y / max(1, GRID_ROW_COUNT - 1)) * 2.0 - 1.0
        vec = [px, py]

        for i in range(PROJECTILE_COUNT):
            if i < len(self.projectiles):
                p = self.projectiles[i]
                nx = (p.position.x / SCREEN_WIDTH) * 2.0 - 1.0
                ny = (p.position.y / SCREEN_HEIGHT) * 2.0 - 1.0
                vx = float(np.tanh(p.velocity.x / self.max_speed_clip))
                vy = float(np.tanh(p.velocity.y / self.max_speed_clip))
                vec += [nx, ny, vx, vy]
            else:
                vec += [0.0, 0.0, 0.0, 0.0]

        return np.array(vec, dtype=np.float32)

    def render(self, mode='human'):
        # headless env: rendering is done by the game's Screen if desired
        return None

    def close(self):
        pass
