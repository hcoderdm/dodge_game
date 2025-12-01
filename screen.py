# screen.py

import pygame

from _helpers import *
from config import (
    SCREEN_INIT_RECT,
    SCREEN_PILLAR_INIT_RECT,
    SCREEN_PILLAR_TARGET,
    GRID_COLUMN_COUNT, 
    GRID_ROW_COUNT, 
    GRID_SQUARE_SIZE, 
    GRID_SQUARE_SPACING, 
    GRID_SQUARE_COLOR
)

class Pillar:
    pillar_image = None

    def __init__(self, x, y):
        """
        
        """
        # Lazy-load pillar image once after pygame.init()
        if Pillar.pillar_image is None:
            image = pygame.Surface(SCREEN_PILLAR_INIT_RECT[2:], pygame.SRCALPHA)
            try:
                asset = pygame.image.load("assets/pillar.png").convert_alpha()
                asset = pygame.transform.scale2x(asset)
                image.blit(asset, (0,0))
            except Exception as e:
                image.fill("#00FF00")
            Pillar.pillar_image = image

        self.image = Pillar.pillar_image
        self.position = pygame.Vector2(x, y)

        # pygame.draw.rect(self.image, "#FF0000", (*SCREEN_PILLAR_TARGET,2,2))

    def update(self, events):
        """
        
        """
        pass

    def render(self, surface):
        """
        
        """
        surface.blit(self.image, self.position)


class PillarGrid():
    """

    """
    @staticmethod
    def calc_pillar_position(col: int, row: int):
        """
        Return the top-left pixel coordinates (x, y) for a grid cell (col,row).
        """
        total_grid_size_x = GRID_COLUMN_COUNT * GRID_SQUARE_SIZE + (GRID_COLUMN_COUNT - 1) * GRID_SQUARE_SPACING
        total_grid_size_y = GRID_ROW_COUNT * GRID_SQUARE_SIZE + (GRID_ROW_COUNT - 1) * GRID_SQUARE_SPACING

        start_x = (SCREEN_INIT_RECT[2] - total_grid_size_x) // 2 + -12 * row - (-12 * GRID_ROW_COUNT) / 2
        start_y = (SCREEN_INIT_RECT[3] - total_grid_size_y) // 2
        
        x = start_x + col * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)
        y = start_y + row * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)
        
        return x, y
    
    def __init__(self):
        """
        
        """
        self.pillars = [
            [
                Pillar(*self.calc_pillar_position(col, row))
                for col in range(GRID_COLUMN_COUNT)
            ] for row in range(GRID_ROW_COUNT)
        ]

    def update(self, events):
        """
        
        """
        for row in self.pillars:
            for pillar in row:
                pillar.update(events)

    def render(self, surface):
        """
        
        """
        for row in self.pillars:
            for pillar in row:
                pillar.render(surface)

class Screen:
    """

    """
    pillar_image = None

    def __init__(self, width, height):
        """
        
        """
        # Must be loaded first
        self.surface = pygame.display.set_mode((width, height), pygame.RESIZABLE, pygame.SRCALPHA)

        # Lazy-load pillar image once after pygame.init()
        if Screen.pillar_image is None:
            image = pygame.Surface(SCREEN_PILLAR_INIT_RECT[2:], pygame.SRCALPHA)
            try:
                asset = pygame.image.load("assets/pillar.png").convert_alpha()
                image.blit(asset, (0,0))
            except Exception as e:
                image.fill("#00FF00")
            Screen.pillar_image = image


        pygame.display.set_caption("To Dodge?")
        
        self.elements = [PillarGrid()]

    def update(self, events):
        """
        
        """
        for element in self.elements:
            element.update(events)

    def render(self, all_sprites):
        """
        
        """
        self.surface.fill("#f8f9fa")

        for element in self.elements:
            element.render(self.surface)

        all_sprites.draw(self.surface)

    def _draw_grid(self):
        """
        
        """

