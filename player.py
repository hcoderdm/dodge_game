# player.py

import pygame

from _helpers import *
from _config import (
    PLAYER_RECT_BODY,
    PLAYER_RECT_IMAGE,
    PLAYER_RECT_SURFACE,
    PILLAR_NUM_COLUMN, 
    PILLAR_NUM_ROW, 
    GRID_SQUARE_SIZE, 
    GRID_SQUARE_SPACING,
    SCREEN_PILLAR_TARGET
)
from screen import Pillar


class Player(pygame.sprite.Sprite):
    """
    
    """
    ACTION_MAP = {
        0: None,  # No-op
        1: 'action_move_left',
        2: 'action_move_right',
        3: 'action_move_up',
        4: 'action_move_down'
    }

    pot_image = None
    total_grid_size_x = None
    total_grid_size_y = None

    _initialized = False

    @classmethod
    def _setup(cls):
        """
        
        """
        # Lazy-load pillar image once after pygame.init()
        surface = pygame.Surface(PLAYER_RECT_SURFACE.size, pygame.SRCALPHA)
        try:
            image = pygame.image.load("assets/pot.png").convert_alpha()
            image = pygame.transform.scale(image, PLAYER_RECT_IMAGE.size)
        except:
            image = pygame.Surface(PLAYER_RECT_IMAGE.size)
            image.fill("#FF00FF")
        surface.blit(image, PLAYER_RECT_IMAGE.topleft)
        cls.pot_image = surface

    def __init__(self, grid_x=0, grid_y=0):
        """
        
        """
        if not Player._initialized:
            Player._setup()
            Player._initialized = True

        super().__init__()

        self.image = Player.pot_image

        self.grid_position = pygame.Vector2(grid_x, grid_y)
        self.position = pygame.Vector2(0, 0)
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        self.rect = pygame.rect.Rect(PLAYER_RECT_BODY)
        self.rect.topleft = self.position

    def update(self, events):
        """
        
        """
        self._update_globals(events)
        
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        # Round values to prevent floating point errors
        self.grid_position.xy = tuple(round(i, 4) for i in self.grid_position.xy)
        self.position.xy = tuple(round(i, 4) for i in self.position.xy)

        self.rect.midbottom = self.position

    def _update_globals(self, events):
        """
        
        """
        pass

    def act(self, action):
        """
        Move player according to action number using ACTION_MAP.
        """
        method_name = self.ACTION_MAP.get(action)
        if method_name:
            getattr(self, method_name)()

    def action_move_left(self):
        """
        
        """
        if self.grid_position.x > 0:
            self.grid_position.x -= 1

    def action_move_right(self):
        """
        
        """
        if self.grid_position.x < PILLAR_NUM_COLUMN - 1:
            self.grid_position.x += 1

    def action_move_up(self):
        """
        
        """
        if self.grid_position.y > 0:
            self.grid_position.y -= 1

    def action_move_down(self):
        """
        
        """
        if self.grid_position.y < PILLAR_NUM_ROW - 1:
            self.grid_position.y += 1

    def _grid_position2position(self, grid_x, grid_y):
        """
        
        """
        # Use the shared grid helper so player aligns with Pillar positions
        x, y = Pillar.map_relative_position(int(grid_x), int(grid_y))
        x += SCREEN_PILLAR_TARGET[0]
        y += SCREEN_PILLAR_TARGET[1]
        return (x, y)

    def render(self, surface):
        """
        
        """
        surface.blit(self.image, self.rect)
