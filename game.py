# game.py

import pygame
import numpy as np
import random

from screen import Screen
from player import Player
from projectile import Projectile
from menu import StartMenu, PauseMenu, GameOverMenu

from _helpers import *
from config import (
    GAME_FPS,
    GAME_STATE_START, 
    GAME_STATE_RUNNING, 
    GAME_STATE_PAUSED, 
    GAME_STATE_OVER,
    PROJECTILE_COUNT,
    SCREEN_WIDTH, 
    SCREEN_HEIGHT
)


class Game:
    """
    
    """
    def __init__(self):
        """
        
        """
        pygame.init()
        
        self.screen = Screen(SCREEN_WIDTH, SCREEN_HEIGHT)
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

        self.all_sprites.empty()

        self.player = Player(2, 2)
        self.all_sprites.add(self.player)

        for _ in range(PROJECTILE_COUNT):
            self.all_sprites.add(Projectile())

        self.game_state = GAME_STATE_RUNNING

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
                    sprite.position.x, 
                    sprite.position.y
                ])
            if isinstance(sprite, Projectile):
                observation.extend([
                    sprite.position.x,
                    sprite.position.y,
                    sprite.velocity.x,
                    sprite.velocity.y,
                    sprite.acceleration.x,
                    sprite.acceleration.y
                ])
        return np.array(observation, dtype=np.float32)

    def step(self, action):
        """
        Applies an action, updates the game, and returns (obs, reward, done, info).
        Action: int or custom type (e.g., 0=left, 1=right, 2=up, 3=down, 4=none)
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

        # Reward: +1 for surviving, -100 for collision
        reward = 1 if not done else -100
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
        self.reset()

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

            self.screen.render(self.all_sprites)
            pygame.display.flip()
            
            self.clock.tick(GAME_FPS)

            if done:
                self.game_state = GAME_STATE_OVER
