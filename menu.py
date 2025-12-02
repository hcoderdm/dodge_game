# menu.py

import pygame

from _helpers import *
from _config import (
    MENU_ANTIALIASING,
    MENU_FPS
)
from _globals import globals


class Menu:
    def __init__(self, surface):
        """
        Initializes the menu with a reference to the display surface and sets up fonts.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        self.surface = surface
        self.font = pygame.font.Font("assets/editundo.ttf", 72)
        self.small_font = pygame.font.Font("assets/editundo.ttf", 36)

    def render(self):
        """
        Renders the menu. Should be overridden by subclasses.

        """
        pass

    def wait_for_key(self, *keys):
        """
        Waits for the user to press any of the specified keys to continue.
        If no keys are provided, any key will break the loop.

        ### Arguments ###
            *keys (int): pygame key constants to wait for (optional).
        """
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                elif event.type == pygame.KEYDOWN:
                    if not keys or event.key in keys:
                        waiting = False
            self.render()
            pygame.time.Clock().tick(MENU_FPS)


class StartMenu(Menu):
    def __init__(self, surface):
        """
        Initializes the start menu with a reference to the display surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        super().__init__(surface)
        self.title_text = self.font.render("To Dodge?", MENU_ANTIALIASING, (255, 255, 255))
        self.instruction_text = self.small_font.render("Press any key to start", MENU_ANTIALIASING, (200, 200, 200))

    def render(self):
        """
        Renders the start menu.

        """
        self.surface.fill((0, 0, 0))
        title_rect = self.title_text.get_rect(center=(globals.screen_rect.width // 2, globals.screen_rect.height // 2 - 50))
        instr_rect = self.instruction_text.get_rect(center=(globals.screen_rect.width // 2, globals.screen_rect.height // 2 + 50))
        self.surface.blit(self.title_text, title_rect)
        self.surface.blit(self.instruction_text, instr_rect)
        pygame.display.flip()

    def wait_for_start(self):
        """
        Waits for the user to press any key to start the game.

        """
        self.wait_for_key()


class PauseMenu(Menu):
    def __init__(self, surface):
        """
        Initializes the pause menu with a reference to the display surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        super().__init__(surface)
        self.title_text = self.font.render("Paused", MENU_ANTIALIASING, (255, 255, 255))
        self.instruction_text = self.small_font.render("Press [ESCAPE] to resume", MENU_ANTIALIASING, (200, 200, 200))

    def render(self):
        """
        Renders the pause menu.

        """
        self.surface.fill((0, 0, 0))
        title_rect = self.title_text.get_rect(center=(globals.screen_rect.width // 2, globals.screen_rect.height // 2 - 50))
        instr_rect = self.instruction_text.get_rect(center=(globals.screen_rect.width // 2, globals.screen_rect.height // 2 + 50))
        self.surface.blit(self.title_text, title_rect)
        self.surface.blit(self.instruction_text, instr_rect)
        pygame.display.flip()

    def wait_for_resume(self):
        """
        Waits for the user to press any key to resume the game.

        """
        self.wait_for_key(pygame.K_ESCAPE)


class GameOverMenu(Menu):
    def __init__(self, surface):
        """
        Initializes the game over menu with a reference to the display surface.

        ### Arguments ###

            surface (pygame.Surface): The surface to render the menu on.

        """
        super().__init__(surface)
        self.title_text = self.font.render("Game Over", MENU_ANTIALIASING, (255, 0, 0))
        self.instruction_text = self.small_font.render("Press [ENTER] to restart", MENU_ANTIALIASING, (200, 200, 200))

    def render(self):
        """
        Renders the game over menu.

        """
        self.surface.fill((0, 0, 0))
        title_rect = self.title_text.get_rect(center=(globals.screen_rect.width // 2, globals.screen_rect.height // 2 - 50))
        instr_rect = self.instruction_text.get_rect(center=(globals.screen_rect.width // 2, globals.screen_rect.height // 2 + 50))
        self.surface.blit(self.title_text, title_rect)
        self.surface.blit(self.instruction_text, instr_rect)
        pygame.display.flip()

    def wait_for_restart(self):
        """
        Waits for the user to press the Enter key to restart the game.

        """
        self.wait_for_key(pygame.K_RETURN)
