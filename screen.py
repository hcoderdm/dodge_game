# screen.py

import pygame

from _helpers import *
from config import (
    SCREEN_WIDTH, 
    SCREEN_HEIGHT, 
    GRID_COLUMN_COUNT, 
    GRID_ROW_COUNT, 
    GRID_SQUARE_SIZE, 
    GRID_SQUARE_SPACING, 
    GRID_SQUARE_COLOR
)


class Screen:
    """

    """
    def __init__(self, width, height):
        """
        
        """
        self.surface = pygame.display.set_mode((width, height))
        pygame.display.set_caption("To Dodge?")

    def update(self, events):
        """
        
        """
        pass

    def render(self, all_sprites):
        """
        
        """
        self.surface.fill((0, 0, 0))
        self._draw_grid()
        all_sprites.draw(self.surface)

    def _draw_grid(self):
        """
        
        """
        total_grid_size_x = GRID_COLUMN_COUNT * GRID_SQUARE_SIZE + (GRID_COLUMN_COUNT - 1) * GRID_SQUARE_SPACING
        total_grid_size_y = GRID_ROW_COUNT * GRID_SQUARE_SIZE + (GRID_ROW_COUNT - 1) * GRID_SQUARE_SPACING
        
        start_x = (SCREEN_WIDTH - total_grid_size_x) // 2
        start_y = (SCREEN_HEIGHT - total_grid_size_y) // 2
        
        for row in range(GRID_ROW_COUNT):
            for col in range(GRID_COLUMN_COUNT):
                x = start_x + col * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)
                y = start_y + row * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)
                pygame.draw.rect(self.surface, GRID_SQUARE_COLOR, (x, y, GRID_SQUARE_SIZE, GRID_SQUARE_SIZE))
