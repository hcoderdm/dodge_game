# game.py

import numpy as np
import pygame
import random
from time import time

from screen import Screen
from player import Player
from projectile import Projectile
from menu import StartMenu, PauseMenu, GameOverMenu

from _helpers import *
from _config import (
    DQN_REWARD_WEIGHT_CENTER_DISTANCE,
    DQN_REWARD_WEIGHT_PROJECTILE_DISTANCE,
    DQN_REWARD_WEIGHT_SURVIVAL,
    GAME_FPS,
    GAME_STATE_START, 
    GAME_STATE_RUNNING, 
    GAME_STATE_PAUSED, 
    GAME_STATE_OVER,
    PROJECTILE_COUNT,
    PILLAR_NUM_COLUMN,
    PILLAR_NUM_ROW,
    GRID_SQUARE_SIZE,
    GRID_SQUARE_SPACING
)
from _globals import globals


class Game:
    """
    
    """
    def __init__(self):
        """
        
        """
        pygame.init()
        
        self.screen = Screen()
        self.clock = pygame.time.Clock()
        self.game_state = GAME_STATE_START
        self.all_sprites = pygame.sprite.Group()

    def reset(self, seed=None, options=None):
        """
        
        """
        if not seed:
            random.seed(seed)

        if not options:
            pass

        # Set 'start' to time() if any is None
        for key in globals.round_stats:
            start_time = globals.round_stats[key]["start"]
            if not start_time is None:
                globals.round_stats[key]["times"].append(time() - start_time)
            globals.round_stats[key]["start"] = time()

        self.all_sprites.empty()

        self.player = Player(PILLAR_NUM_COLUMN // 2, PILLAR_NUM_ROW // 2)
        self.all_sprites.add(self.player)

        for _ in range(PROJECTILE_COUNT):
            self.all_sprites.add(Projectile())

        self.game_state = GAME_STATE_RUNNING

        # self.screen.render_start()

    def start(self):
        """
        Handle the start menu and transition to running state.
        """
        start_menu = StartMenu(self.screen.surface)
        start_menu.wait_for_start()
        self.reset()
        self.game_state = GAME_STATE_RUNNING

    def pause(self):
        """
        Handle the pause menu and resume game.
        """
        pause_menu = PauseMenu(self.screen.surface)
        pause_menu.wait_for_resume()
        self.game_state = GAME_STATE_RUNNING

    def over(self):
        """
        Handle the game over menu and restart game.
        """
        gameover_menu = GameOverMenu(self.screen.surface)
        gameover_menu.wait_for_restart()
        self.reset()
        self.game_state = GAME_STATE_RUNNING

    def get_observation(self):
        """
        Returns a numpy array representing the current game state for RL agent.
        """
        observation = []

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
                    # sprite.acceleration.x,
                    # sprite.acceleration.y
                ])
        
        return np.array(observation, dtype=np.float32)

    def reward_function(self):
        """
        Computes reward based on the sum of distances between the player and all projectiles.
        Larger distance yields higher reward. Penalize collision strongly.
        """
        screen_size = np.array(globals.screen_rect.size)
        screen_diagonal_length = np.sqrt((screen_size ** 2).sum())
        screen_center = np.array(screen_size / 2.0)
        player_pos = np.array(self.player.rect.center)

        # Incentive for being near the center square
        grid_dim = np.array([
            PILLAR_NUM_COLUMN * GRID_SQUARE_SIZE + (PILLAR_NUM_COLUMN - 1) * GRID_SQUARE_SPACING,
            PILLAR_NUM_COLUMN * GRID_SQUARE_SIZE + (PILLAR_NUM_ROW - 1) * GRID_SQUARE_SPACING
        ])
        center_dist = (np.abs(player_pos - screen_center) * grid_dim).sum()
        norm_center_dist = max(1 - (center_dist / np.prod(grid_dim)), 0.0)

        # Incentive for avoiding projectiles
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

    def step(self, action):
        """
        Applies an action, updates the game, and returns (obs, reward, done, info).
        Reward is based on the average distance between player and all projectiles.
        """
        # Map action to player movement
        self.player.act(action)

        # Update projectiles with player as target
        for sprite in self.all_sprites:
            if isinstance(sprite, Player):
                sprite.update([])
            if isinstance(sprite, Projectile):
                sprite.update([], target=self.player.rect.center)

        # Check collisions
        done = False
        for sprite in self.all_sprites:
            if isinstance(sprite, Projectile):
                if self.player.rect.colliderect(sprite.rect):
                    done = True
                    break

        # Reward: average distance if alive, -100 if collision
        if not done:
            reward = self.reward_function()
        else:
            reward = -100
        observation = self.get_observation()
        information = {}

        return observation, reward, done, information

    def reset_env(self):
        """
        Resets the game for RL agent and returns initial observation and info dict.
        """
        self.reset()
        info = {}
        return self.get_observation(), info

    def run(self):
        """
        Main game loop using RL-compatible step function.
        """
        while True:
            if self.game_state == GAME_STATE_START:
                self.start()
                continue
            if self.game_state == GAME_STATE_PAUSED:
                self.pause()
                continue
            if self.game_state == GAME_STATE_OVER:
                self.over()
                continue

            events = pygame.event.get()
            action = 0

            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.game_state = GAME_STATE_PAUSED
                    elif event.key == pygame.K_e:
                        self.game_state = GAME_STATE_OVER
                    elif event.key == pygame.K_r:
                        self.reset()
                    elif event.key == pygame.K_LEFT:
                        action = 1
                    elif event.key == pygame.K_RIGHT:
                        action = 2
                    elif event.key == pygame.K_UP:
                        action = 3
                    elif event.key == pygame.K_DOWN:
                        action = 4

            observation, reward, done, information = self.step(action)

            if done and not pygame.key.get_pressed()[pygame.K_z]:
                self.game_state = GAME_STATE_OVER

            self.screen.update(events)
            self.screen.render(self.all_sprites)
            pygame.display.flip()
            
            self.clock.tick(GAME_FPS)