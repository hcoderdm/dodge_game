# menu.py

import pygame

from screen import PillarElement

from _config import (
    MENU_FONT_COLOR_DARK,
    MENU_FONT_COLOR_PRIMARY,
    MENU_FPS,
    GAME_DURATION,
    MENU_FONT_ANTIALIASING,
    SCREEN_ELEMENTS_PILLAR_NUM_COLUMN,
    SCREEN_ELEMENTS_PILLAR_NUM_ROW
)
from _globals import globals


class Menu:
    def __init__(self, surface: pygame.surface.Surface):
        """
        Initialize the menu with fonts and the target surface.

        :param surface: The pygame surface to render the menu on.
        :type surface: pygame.surface.Surface
        """
        self.surface = surface

        self.font_small = pygame.font.Font("assets/editundo.ttf", 18)
        self.font_medium = pygame.font.Font("assets/editundo.ttf", 36)
        self.font_large = pygame.font.Font("assets/editundo.ttf", 72)

    def _tick(self, fps: int = MENU_FPS):
        """
        Process events, update menu state, render, and maintain target FPS.
        
        :param fps: Frames per second for menu loop.
        :type fps: int
        """
        # check event stack
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        self._update(events)
        self._render(self.surface)
        
        pygame.display.flip()
        pygame.time.Clock().tick(fps)

    def _update(self, events: list[pygame.Event]):
        """
        Update menu state based on events (stub for future logic).

        :param events: List of pygame events.
        :type events: list[pygame.Event]
        """
        pass

    def _render(self, surface: pygame.surface.Surface):
        """
        Render the menu background (default magenta fill).

        :param surface: The pygame surface to render on.
        :type surface: pygame.surface.Surface
        """
        surface.fill("#FF00FF")

    def run_for(self, seconds: int | float):
        """
        Run the menu loop for a given number of seconds.

        :param seconds: Duration to run the menu (seconds).
        :type seconds: int | float
        """
        for _ in range(int(seconds * MENU_FPS)):
            self._tick()

    def run_until_key(self, *keys: int):
        """
        Run the menu loop until any specified key is pressed.

        :param keys: Key codes to check for press events.
        :type keys: int
        """
        while True:
            # Check if escape key has been pressed
            just_pressed = pygame.key.get_just_pressed()
            if keys:
                if any(just_pressed[k] for k in keys):
                    return
            elif any(just_pressed):
                return
            
            self._tick()


class StartMenu(Menu):
    def __init__(self, surface: pygame.surface.Surface):
        """
        Initialize the start menu with title, subtitle, info, and images.

        :param surface: The pygame surface to render the menu on.
        :type surface: pygame.surface.Surface
        """
        super().__init__(surface)

        # Create text surfaces to render
        self.title_text = self.font_large.render("To Dodge?", MENU_FONT_ANTIALIASING, "#FFFFFF")
        self.title_shadow_text = self.font_large.render("To Dodge?", MENU_FONT_ANTIALIASING, (109, 100, 88))
        self.subtitle_text = self.font_medium.render(" Press [RETURN] to start ", MENU_FONT_ANTIALIASING, "#FFFFFF", MENU_FONT_COLOR_PRIMARY)
        self.info_topleft_text = self.font_small.render("A CS50 Final Project", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
        self.info_topright_text = self.font_small.render("Created by D. Mir. '29", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
        self.info_bottomleft_text = self.font_small.render(f"How good are -YOU- at dodging? Better than an AI?\nYou have {GAME_DURATION} sec to prove yourself. (Move with the arrow keys).", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
        self.info_bottomright_text = self.font_small.render("", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)

        # Create image surfaces to render
        self.backdrop_image = pygame.transform.scale_by(pygame.image.load("assets/grassy_backdrop.png").convert_alpha(), 2)
        self.human_image = pygame.transform.scale_by(pygame.image.load("assets/pot.png").convert_alpha(), 2)
        self.model_image = pygame.transform.scale_by(pygame.image.load("assets/pot.png").convert_alpha(), 2)
        self.model_image.set_alpha(128)

    def _render(self, surface: pygame.surface.Surface):
        """
        Render the start menu with title, subtitle, info, and images.

        :param surface: The pygame surface to render on.
        :type surface: pygame.surface.Surface
        """
        # Create text rects from current state of surface
        title_rect = self.title_text.get_rect(center=(surface.width // 2 - 41, surface.height // 2 - 82))
        title_shadow_rect = title_rect.move(4, 4)
        subtitle_rect = self.subtitle_text.get_rect(center=(surface.width // 2, surface.height // 2 - 20))
        subtitle_outline_rect = pygame.rect.Rect(subtitle_rect.x - 2, subtitle_rect.y - 2, subtitle_rect.width + 4, subtitle_rect.height + 4)
        info_topleft_rect = self.info_topleft_text.get_rect(topleft=(12, 8))
        info_topright_rect = self.info_topleft_text.get_rect(topright=(surface.width - 12, 8))
        info_bottomleft_rect = self.info_bottomleft_text.get_rect(bottomleft=(12, surface.height - 8))
        info_bottomright_rect = self.info_bottomright_text.get_rect(bottomright=(surface.width - 12, surface.height - 8))

        # Create image rects from current state of surface
        backdrop_rect = self.backdrop_image.get_rect(center=(surface.width // 2, surface.height // 2))
        human_rect = self.human_image.get_rect(bottomleft=(title_rect.bottomright[0] + 8, title_rect.bottomright[1] - 4))
        model_rect = self.model_image.get_rect(bottomleft=(title_rect.bottomright[0] + 28, title_rect.bottomright[1] - 4))

        # Blit images with rects onto surface
        surface.fill((255, 255, 255))
        surface.blit(self.backdrop_image, backdrop_rect)
        surface.blit(self.title_shadow_text, title_shadow_rect)
        surface.blit(self.title_text, title_rect)
        pygame.draw.rect(surface, "#FFFFFF", subtitle_outline_rect)
        surface.blit(self.subtitle_text, subtitle_rect)
        surface.blit(self.model_image, model_rect)
        surface.blit(self.human_image, human_rect)
        surface.blit(self.info_topleft_text, info_topleft_rect)
        surface.blit(self.info_topright_text, info_topright_rect)
        surface.blit(self.info_bottomleft_text, info_bottomleft_rect)
        surface.blit(self.info_bottomright_text, info_bottomright_rect)

        # Update screen
        pygame.display.flip()


class LoadMenu(Menu):
    """
    
    """
    def __init__(self, surface: pygame.surface.Surface):
        """
        Initialize the load menu with the target surface.

        :param surface: The pygame surface to render the menu on.
        :type surface: pygame.surface.Surface
        """
        super().__init__(surface)

    def run(self, surface: pygame.surface.Surface):
        """
        Render the load menu with animated text and pillar grid, then countdown.

        :param surface: The pygame surface to render the menu on.
        :type surface: pygame.surface.Surface
        """
        surface.fill((255, 255, 255))
        pygame.time.Clock().tick(10)
        pygame.display.flip()

        # Animated text lines
        lines = [
            "A",
            "B",
            "C",
            "D",
            "E"
        ]

        # Line by line, draw lines to screen (to be used for instructions)
        line_start = 8
        for line in lines:
            center_text = self.font_small.render(line, MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
            center_rect = center_text.get_rect(topleft=(8, line_start))
            surface.blit(center_text, center_rect)
            pygame.event.get()
            pygame.display.flip()
            pygame.time.Clock().tick(1 / 0.2)
            line_start += center_rect.height

        # Pause temporarily before columns are rendered
        surface.fill((255, 255, 255))
        pygame.time.Clock().tick(1 / 0.1)
        pygame.display.flip()

        # Animate pillar grid
        for row in range(SCREEN_ELEMENTS_PILLAR_NUM_ROW):
            for col in range(SCREEN_ELEMENTS_PILLAR_NUM_COLUMN):
                PillarElement(col, row).render(surface)
                pygame.event.get()
                pygame.display.flip()
                pygame.time.Clock().tick(1 / 0.02)

        # Countdown sequence
        lines = [
            "Ready?",
            "3",
            "2",
            "1",
            "Dodge!"
        ]

        # Animate start timer countdown
        pygame.time.Clock().tick(1)
        for line in lines:
            center_text = self.font_large.render(line, MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
            center_rect = center_text.get_rect(midtop=(globals.screen_rect.width // 2, 8))
            surface.blit(center_text, center_rect)
            pygame.event.get()
            pygame.display.flip()
            pygame.time.Clock().tick(1)
            pygame.draw.rect(surface, (255, 255, 255), center_rect)


class GameOverMenu(Menu):
    def __init__(self, surface: pygame.surface.Surface):
        """
        Initialize the game over menu with stats and images.

        :param surface: The pygame surface to render the menu on.
        :type surface: pygame.surface.Surface
        """
        super().__init__(surface)

        # Create text surfaces to render
        self.title_text = self.font_large.render("Round Over", MENU_FONT_ANTIALIASING, "white")
        self.title_shadow_text = self.font_large.render("Round Over", MENU_FONT_ANTIALIASING, (109, 100, 88))
        self.subtitle_text = self.font_medium.render(" Press [r] to reset ", MENU_FONT_ANTIALIASING, "#FFFFFF", MENU_FONT_COLOR_PRIMARY)
        self.info_topleft_text = self.font_small.render("A CS50 Final Project", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
        self.info_topright_text = self.font_small.render("Created by D. Mir. '29", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
        self.info_bottomleft_text = self.font_small.render(f"-Human-\nRounds: {globals.get_attempt_number("human")}\nMin: {globals.get_min_time("human"):.2f}s\nMax: {globals.get_max_time("human"):.2f}s\nAvg: {globals.get_avg_time("human"):.2f}s", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)
        self.info_bottomright_text = self.font_small.render(f"-Model-\nRounds: {globals.get_attempt_number("model")}\nMin: {globals.get_min_time("model"):.2f}s\nMax: {globals.get_max_time("model"):.2f}s\nAvg: {globals.get_avg_time("model"):.2f}s", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK)

        # Create image surfaces to render
        self.backdrop_image = pygame.transform.scale_by(pygame.image.load("assets/stony_backdrop.png").convert_alpha(), 2)

    def _render(self, surface: pygame.surface.Surface):
        """
        Render the game over menu with stats and images.

        :param surface: The pygame surface to render on.
        :type surface: pygame.surface.Surface
        """
        # Create text rects from current state of surface
        title_rect = self.title_text.get_rect(center=(surface.width // 2, surface.height // 2 - 82))
        title_shadow_rect = title_rect.move(4, 4)
        subtitle_rect = self.subtitle_text.get_rect(center=(surface.width // 2, surface.height // 2 - 20))
        subtitle_outline_rect = pygame.rect.Rect(subtitle_rect.x - 2, subtitle_rect.y - 2, subtitle_rect.width + 4, subtitle_rect.height + 4)
        info_topleft_rect = self.info_topleft_text.get_rect(topleft=(12, 8))
        info_topright_rect = self.info_topleft_text.get_rect(topright=(surface.width - 12, 8))
        info_bottomleft_rect = self.info_bottomleft_text.get_rect(bottomleft=(12, surface.height - 8))
        info_bottomright_rect = self.info_bottomright_text.get_rect(bottomright=(surface.width - 12, surface.height - 8))

        # Create image rects from current state of surface
        backdrop_rect = self.backdrop_image.get_rect(center=(surface.width // 2, surface.height // 2))

        # Blit images with rects onto surface
        surface.fill((255, 255, 255))
        surface.blit(self.backdrop_image, backdrop_rect)
        surface.blit(self.title_shadow_text, title_shadow_rect)
        surface.blit(self.title_text, title_rect)
        pygame.draw.rect(surface, "#FFFFFF", subtitle_outline_rect)
        surface.blit(self.subtitle_text, subtitle_rect)
        surface.blit(self.info_topleft_text, info_topleft_rect)
        surface.blit(self.info_topright_text, info_topright_rect)
        surface.blit(self.info_bottomleft_text, info_bottomleft_rect)
        surface.blit(self.info_bottomright_text, info_bottomright_rect)

        # Update screen
        pygame.display.flip()
