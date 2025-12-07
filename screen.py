# screen.py

import pygame
import time

from _config import (
    GAME_DURATION,
    MENU_FONT_COLOR_DARK,
    MENU_FONT_COLOR_PRIMARY,
    MENU_SPACING,
    MENU_FONT_ANTIALIASING,
    SCREEN_ELEMENTS_PILLAR_NUM_COLUMN,
    SCREEN_ELEMENTS_PILLAR_NUM_ROW,
    SCREEN_ELEMENTS_PILLAR_RECT_BODY,
    SCREEN_ELEMENTS_PILLAR_RECT_BOTTOM,
    SCREEN_ELEMENTS_PILLAR_RECT_IMAGE,
    SCREEN_ELEMENTS_PILLAR_RECT_SURFACE,
    SCREEN_ELEMENTS_PILLAR_SPACING,
    SCREEN_RECT,
    MENU_FONT_COLOR_PRIMARY,
    MENU_FONT_COLOR_DARK,
    ASSET_SCALE
)
from _globals import globals


class StatisticsElement:
    """
    
    """
    def __init__(self):
        """
        Initialize HUD fonts for rendering stats and labels.
        """
        self.text_small = pygame.font.Font("assets/editundo.ttf", 18)
        self.text_medium = pygame.font.Font("assets/editundo.ttf", 24)
        self.text_large = pygame.font.Font("assets/editundo.ttf", 72)

    def update(self, events: list[pygame.Event]):
        """
        Update HUD state (stub for future event handling).

        :param events: List of pygame events.
        :type events: list[pygame.Event]
        """
        pass

    def render(self, surface: pygame.Surface):
        """
        Render HUD stats for both human and model players.

        :param surface: The surface to render HUD on.
        :type surface: pygame.Surface
        """
        self._render_stats(surface, "human", text_align="left")
        self._render_stats(surface, "model", text_align="right")

    def _render_stats(self, surface: pygame.Surface, player_key: str, text_align: str = "left"):
        """
        Render stats for a given player in the HUD.

        :param surface: The surface to render on.
        :param player_key: Player key ('human' or 'model').
        :param text_align: Text alignment ('left', 'center', 'right').
        """

        lines = [
            [ # Title ("Player" or "Model")
                self.text_medium.render(f"-{player_key.capitalize()}-", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY),
            ],
            [  # Line break
            ],
            [ # Current attempt number (2 colors)
                self.text_medium.render("Attempt ", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK), 
                self.text_medium.render(str(globals.get_attempt_number(player_key)), MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
            ],
            [ # Length of current attempt, only numeric
                self.text_medium.render(f"{globals.get_attempt_start(player_key):.1f}s", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
            ],
            [ # Line break
            ],
            [ # Min attempt duration
                self.text_small.render("Min: ", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK), 
                self.text_small.render(f"{globals.get_min_time(player_key):.2f}s", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
            ],
            [ # Max attempt duration
                self.text_small.render("Max: ", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK), 
                self.text_small.render(f"{globals.get_max_time(player_key):.2f}s", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
            ],
            [ # Average attempt duration
                self.text_small.render("Avg: ", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_DARK), 
                self.text_small.render(f"{globals.get_avg_time(player_key):.2f}s", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
            ],
        ]

        cursor_position = pygame.Vector2(0, 0)

        for line_span in lines:

            # Empty lists are for blank spaces
            if not line_span:
                cursor_position.y += MENU_SPACING
                continue

            row_width = sum(segment.get_width() for segment in line_span if segment is not None) + MENU_SPACING * (len(line_span) - 1)
            max_height = max((segment.get_height() for segment in line_span if segment is not None), default=0)

            # Handle text alignment, model uses "right"
            match text_align:
                case "left":
                    cursor_position.x = MENU_SPACING
                case "center":
                    cursor_position.x = (surface.width - row_width) // 2
                case "right":
                    cursor_position.x = surface.width - MENU_SPACING - row_width

            # Blit each section of the line onto the screen
            for segment in line_span:
                surface.blit(segment, (cursor_position.x, cursor_position.y))
                cursor_position.x += segment.get_width()

            cursor_position.y += max_height if max_height > 0 else MENU_SPACING


class PillarElement:
    """
    
    """
    pillar_image = None
    total_grid_size_x = SCREEN_ELEMENTS_PILLAR_NUM_COLUMN * SCREEN_ELEMENTS_PILLAR_RECT_BODY.width + (SCREEN_ELEMENTS_PILLAR_NUM_COLUMN - 1) * (SCREEN_ELEMENTS_PILLAR_SPACING - 16)
    total_grid_size_y = (SCREEN_ELEMENTS_PILLAR_NUM_COLUMN - 1) * (SCREEN_ELEMENTS_PILLAR_RECT_BOTTOM.height + SCREEN_ELEMENTS_PILLAR_SPACING) + SCREEN_ELEMENTS_PILLAR_RECT_BODY.height
    _initialized = False

    @classmethod
    def _setup(cls):
        """
        Initialize the static pillar_image for all Pillar instances.
        Loads and scales the pillar image, or creates a fallback if loading fails.
        """
        surface = pygame.Surface(SCREEN_ELEMENTS_PILLAR_RECT_SURFACE.size, pygame.SRCALPHA)
        try:
            image = pygame.image.load("assets/pillar.png").convert_alpha()
            image = pygame.transform.scale_by(image, ASSET_SCALE)
        except Exception:
            # Fallback: magenta box if image load fails
            image = pygame.Surface(SCREEN_ELEMENTS_PILLAR_RECT_IMAGE.size)
            image.fill("#FF00FF")
        surface.blit(image, SCREEN_ELEMENTS_PILLAR_RECT_IMAGE.topleft)

        cls.pillar_image = surface

    @staticmethod
    def map_relative_position(col: int, row: int) -> tuple[int, int]:
        """
        Compute the top-left pixel coordinates (x, y) for a grid cell (col, row).

        :param col: Grid column index.
        :param row: Grid row index.
        :return: (x, y) pixel coordinates.
        """
        x = (globals.screen_rect.width - PillarElement.total_grid_size_x) // 2
        y = (globals.screen_rect.height - PillarElement.total_grid_size_y) // 2

        x += col * (SCREEN_ELEMENTS_PILLAR_RECT_BOTTOM.width + SCREEN_ELEMENTS_PILLAR_SPACING) - row * 16
        y += row * (SCREEN_ELEMENTS_PILLAR_RECT_BOTTOM.height + SCREEN_ELEMENTS_PILLAR_SPACING)

        return x, y

    def __init__(self, col: int, row: int):
        """
        Initialize a Pillar at the given grid column and row.

        :param col: Grid column index.
        :param row: Grid row index.
        """
        if not PillarElement._initialized:
            PillarElement._setup()
            PillarElement._initialized = True

        self.col = col
        self.row = row

        self.image = PillarElement.pillar_image
        self.position = pygame.Vector2(*PillarElement.map_relative_position(self.col, self.row))
        self.rect = self.image.get_rect(topleft=self.position)

    def update(self, events: list[pygame.Event]):
        """
        Update the pillar's position and rect based on grid coordinates.

        :param events: List of pygame events.
        :type events: list[pygame.Event]
        """
        self.position.xy = PillarElement.map_relative_position(self.col, self.row)
        self.rect.topleft = self.position

    def render(self, surface: pygame.Surface):
        """
        Render the pillar image at its position on the given surface.

        :param surface: The surface to render the pillar on.
        :type surface: pygame.Surface
        """
        surface.blit(self.image, self.position)


class TimerElement:
    """
    
    """
    def __init__(self):
        """
        Initialize the countdown timer with starting value and font.
        """
        self.value = GAME_DURATION
        self.text_large = pygame.font.Font("assets/editundo.ttf", 72)

    def update(self, events: list[pygame.Event]):
        """
        Update the countdown timer value based on elapsed time.
        
        :param events: List of pygame events.
        :type events: list[pygame.Event]
        """
        elapsed_time = time.time() - globals.start_time
        self.value = GAME_DURATION - elapsed_time

    def render(self, surface: pygame.Surface):
        """
        Render the current countdown value centered at the top of the surface.
        Clamp value to non-negative and format with one decimal place.

        :param surface: The surface to render the timer on.
        :type surface: pygame.Surface
        """
        display_value = max(0.0, self.value)
        display_text = self.text_large.render(f"{display_value:.0f}", MENU_FONT_ANTIALIASING, MENU_FONT_COLOR_PRIMARY)
        display_rect = display_text.get_rect(midtop=(surface.width // 2, MENU_SPACING))
        surface.blit(display_text, display_rect)

class Screen:
    """

    """

    def __init__(self):
        """
        Initialize the main game screen, load pillar image, and create elements.
        """
        self.surface = pygame.display.set_mode(SCREEN_RECT.size, pygame.RESIZABLE, pygame.SRCALPHA)
        pygame.display.set_caption("To Dodge?")

        self.elements = []

        # Create grid of pillars, and create statistics/timer elements
        for row in range(SCREEN_ELEMENTS_PILLAR_NUM_ROW):
            for col in range(SCREEN_ELEMENTS_PILLAR_NUM_COLUMN):
                self.elements.append(PillarElement(col, row))

        self.elements.append(StatisticsElement())
        self.elements.append(TimerElement())

    def update(self, events: list[pygame.Event]):
        """
        Update all screen elements with the given events.

        :param events: List of pygame events.
        :type events: list[pygame.Event]
        """
        for element in self.elements:
            element.update(events)

    def render(self):
        """
        Render all screen elements and game sprites to the display surface.
        """
        self.surface.fill("#f8f9fa")

        for element in self.elements:
            element.render(self.surface)
