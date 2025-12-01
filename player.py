# player.py

import pygame

from _helpers import *
from config import (
    PLAYER_HITBOX_RECT,
    PLAYER_INIT_RECT,
    GRID_COLUMN_COUNT, 
    GRID_ROW_COUNT, 
    GRID_SQUARE_SIZE, 
    GRID_SQUARE_SPACING, 
    SCREEN_INIT_RECT,
    SCREEN_PILLAR_TARGET
)
from screen import PillarGrid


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

    player_image = None  # Will be loaded after pygame.init()

    def __init__(self, grid_x=0, grid_y=0):
        """
        
        """
        super().__init__()

        # Lazy-load player image once after pygame.init()

        if Player.player_image is None:
            image = pygame.Surface(PLAYER_INIT_RECT[2:], pygame.SRCALPHA)
            try:
                asset = pygame.image.load("assets/pot2.png").convert_alpha()
                asset = pygame.transform.scale(asset, image.get_size())
                image.blit(asset, (0,0))
            except Exception as e:
                image.fill("#00FF00")
            Player.player_image = image

        # Load alpha image and blit to self.image
        self.image = pygame.Surface(PLAYER_INIT_RECT[2:], pygame.SRCALPHA)
        # self.image.fill("#0000FF")
        # pygame.draw.rect(self.image, "#00FF00", PLAYER_HITBOX_RECT)
        pygame.Surface.blit(self.image, Player.player_image)

        self.grid_position = pygame.Vector2(grid_x, grid_y)
        self.position = pygame.Vector2(0, 0)
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        self.rect = pygame.rect.Rect(PLAYER_HITBOX_RECT)
        self.rect.topleft = self.position

    def update(self, events):
        """
        
        """
        self.position.xy = self._grid_position2position(*self.grid_position.xy)

        # Round values to prevent floating point errors
        self.grid_position.xy = tuple(round(i, 4) for i in self.grid_position.xy)
        self.position.xy = tuple(round(i, 4) for i in self.position.xy)

        self.rect.midbottom = self.position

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
        # Use the shared grid helper so player aligns with PillarGrid positions
        x, y = PillarGrid.calc_pillar_position(int(grid_x), int(grid_y))
        x += SCREEN_PILLAR_TARGET[0]
        y += SCREEN_PILLAR_TARGET[1]
        return (x, y)

    def render(self, surface):
        """
        
        """
        surface.blit(self.image, self.rect)
