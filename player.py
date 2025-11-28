# player.py

import pygame

from _helpers import *
from config import (
    PLAYER_SIZE,
    GRID_COLUMN_COUNT, 
    GRID_ROW_COUNT, 
    GRID_SQUARE_SIZE, 
    GRID_SQUARE_SPACING, 
    SCREEN_WIDTH, 
    SCREEN_HEIGHT
)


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

    def __init__(self, grid_x=0, grid_y=0):
        """
        
        """
        super().__init__()

        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        self.image.fill((0, 255, 0))

        self.grid_position = pygame.Vector2(grid_x, grid_y)
        self.position = pygame.Vector2(0, 0)
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        self.rect = self.image.get_rect()
        self.rect.topleft = self.position

    def update(self, events):
        """
        
        """
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        # Round values to prevent floating point errors
        self.grid_position.xy = tuple(round(i, 4) for i in self.grid_position.xy)
        self.position.xy = tuple(round(i, 4) for i in self.position.xy)

        self.rect.topleft = self.position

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
        if self.grid_position.x < GRID_COLUMN_COUNT - 1:
            self.grid_position.x += 1

    def action_move_up(self):
        """
        
        """
        if self.grid_position.y > 0:
            self.grid_position.y -= 1

    def action_move_down(self):
        """
        
        """
        if self.grid_position.y < GRID_ROW_COUNT - 1:
            self.grid_position.y += 1

    def _grid_position2position(self, grid_x, grid_y):
        """
        
        """
        grid_size_x = GRID_COLUMN_COUNT * GRID_SQUARE_SIZE + (GRID_COLUMN_COUNT - 1) * GRID_SQUARE_SPACING
        grid_size_y = GRID_ROW_COUNT * GRID_SQUARE_SIZE + (GRID_ROW_COUNT - 1) * GRID_SQUARE_SPACING
        
        grid_offset_x = (SCREEN_WIDTH - grid_size_x) // 2
        grid_offset_y = (SCREEN_HEIGHT - grid_size_y) // 2

        return (
            grid_offset_x + grid_x * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING),
            grid_offset_y + grid_y * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)
        )

    def render(self, surface):
        """
        
        """
        surface.blit(self.image, self.rect)
