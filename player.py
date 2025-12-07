# player.py

import pygame

from screen import PillarElement

from _config import (
    ASSET_SCALE,
    SCREEN_ELEMENTS_PILLAR_NUM_COLUMN,
    SCREEN_ELEMENTS_PILLAR_NUM_ROW,
    PLAYER_RECT_BODY,
    PLAYER_RECT_IMAGE,
    PLAYER_RECT_SURFACE,
    SCREEN_ELEMENTS_PILLAR_OFFSET
)
from _helpers import *


class Player(pygame.sprite.Sprite):
    """
    
    """
    ACTION_MAP = {
        0: None,  # No-op
        1: "_action_move_left",
        2: "_action_move_right",
        3: "_action_move_up",
        4: "_action_move_down"
    }

    pot_image = None
    total_grid_size_x = None
    total_grid_size_y = None

    _initialized = False

    @classmethod
    def _setup(cls):
        """
        Initializes the static pot_image for the Player class.
        Loads and scales the player image, or creates a fallback if loading fails.
        """
        surface = pygame.Surface(PLAYER_RECT_SURFACE.size, pygame.SRCALPHA)
        try:
            image = pygame.image.load("assets/pot.png").convert_alpha()
            image = pygame.transform.scale_by(image, ASSET_SCALE)
        except Exception:
            # Fallback: magenta box if image load fails
            image = pygame.Surface(PLAYER_RECT_IMAGE.size)
            image.fill("#FF00FF")
        surface.blit(image, PLAYER_RECT_IMAGE.topleft)

        cls.pot_image = surface

    def __init__(self):
        """
        Initialize a Player instance, setting up image, position, and rect.
        Call reset() to initialize dynamic state.
        """
        super().__init__()

        if not Player._initialized:
            Player._setup()
            Player._initialized = True

        self.image = Player.pot_image
        self.grid_position = pygame.Vector2(0, 0)
        self.position = pygame.Vector2(0, 0)
        self.rect = pygame.rect.Rect(PLAYER_RECT_BODY)

        # Initialize (reset) dynamic state
        self.reset()

    def reset(self):
        """
        Reset the player's dynamic state to initial values (centered on grid).
        """
        self.grid_position.xy = (SCREEN_ELEMENTS_PILLAR_NUM_COLUMN // 2, SCREEN_ELEMENTS_PILLAR_NUM_ROW // 2)

        # Compute world position aligned to pillar/grid
        pos_x, pos_y = self._grid_position2position(int(self.grid_position.x), int(self.grid_position.y))
        self.position.xy = (pos_x, pos_y)

        # Align rect to position
        self.rect.midbottom = self.position

    def update(self, events: list[pygame.Event]):
        """
        Update the player's state based on events and grid position.
        Rounds position values to avoid floating point errors.

        :param events: List of pygame events.
        :type events: list[pygame.Event]
        """
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        self.grid_position.xy = tuple(round(i, 4) for i in self.grid_position.xy)
        self.position.xy = tuple(round(i, 4) for i in self.position.xy)

        self.rect.midbottom = self.position

    def act(self, action: int):
        """
        Perform an action based on the action integer.
        Maps the action to a method and calls it if valid.

        :param action: The action to perform (0-4).
        :type action: int
        """
        method_name = self.ACTION_MAP.get(action)
        if method_name:
            getattr(self, method_name)()

    def _action_move_left(self):
        """
        Move the player one grid cell to the left, if possible.
        """
        if self.grid_position.x > 0:
            self.grid_position.x -= 1

    def _action_move_right(self):
        """
        Move the player one grid cell to the right, if possible.
        """
        if self.grid_position.x < SCREEN_ELEMENTS_PILLAR_NUM_COLUMN - 1:
            self.grid_position.x += 1

    def _action_move_up(self):
        """
        Move the player one grid cell up, if possible.        
        """
        if self.grid_position.y > 0:
            self.grid_position.y -= 1

    def _action_move_down(self):
        """
        Move the player one grid cell down, if possible.
        """
        if self.grid_position.y < SCREEN_ELEMENTS_PILLAR_NUM_ROW - 1:
            self.grid_position.y += 1

    def _grid_position2position(self, grid_x: int, grid_y: int) -> tuple[float, float]:
        """
        Convert grid coordinates to world position, aligned with Pillar positions.

        :param grid_x: Grid x-coordinate.
        :type grid_x: int
        :param grid_y: Grid y-coordinate.
        :type grid_y: int
        :return: (x, y) world position.
        :rtype: tuple[float, float]
        """
        position = pygame.Vector2(0,0)
        position.xy = PillarElement.map_relative_position(int(grid_x), int(grid_y))
        position.x += SCREEN_ELEMENTS_PILLAR_OFFSET[0]
        position.y += SCREEN_ELEMENTS_PILLAR_OFFSET[1]

        return position.xy

    def render(self, surface: pygame.Surface):
        """
        Render the player image onto the given surface.

        :param surface: The surface to render the player on.
        :type surface: pygame.Surface
        """
        surface.blit(self.image, self.rect)