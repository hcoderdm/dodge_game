# game.py

import pygame

from screen import Screen
from player import Player
from projectile import Projectile
from menu import StartMenu, PauseMenu, GameOverMenu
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

    def reset(self):
        """
        
        """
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

    def run(self):
        """
        Main game loop.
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

            self.screen.update(events)
            for sprite in self.all_sprites:
                sprite.update(events)

            for sprite in self.all_sprites:
                if isinstance(sprite, Projectile):
                    if self.player.rect.colliderect(sprite.rect):
                        self.game_state = GAME_STATE_OVER
                        break

            self.screen.render(self.all_sprites)
            pygame.display.flip()

            self.clock.tick(GAME_FPS)
