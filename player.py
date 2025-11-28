# player.py

import pygame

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
    def __init__(self, grid_x, grid_y):
        """
        
        """
        super().__init__()

        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        self.image.fill((0, 255, 0))
        self.rect = self.image.get_rect()
        self.grid_pos = pygame.Vector2(grid_x, grid_y)
        self.update_pixel_position()

    def update(self, events):
        """
        
        """
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.move_left()
                elif event.key == pygame.K_RIGHT:
                    self.move_right()
                elif event.key == pygame.K_UP:
                    self.move_up()
                elif event.key == pygame.K_DOWN:
                    self.move_down()

    def move_left(self):
        """
        
        """
        if self.grid_pos.x > 0:
            self.grid_pos.x -= 1
            self.update_pixel_position()

    def move_right(self):
        """
        
        """
        if self.grid_pos.x < GRID_COLUMN_COUNT - 1:
            self.grid_pos.x += 1
            self.update_pixel_position()

    def move_up(self):
        """
        
        """
        if self.grid_pos.y > 0:
            self.grid_pos.y -= 1
            self.update_pixel_position()

    def move_down(self):
        """
        
        """
        if self.grid_pos.y < GRID_ROW_COUNT - 1:
            self.grid_pos.y += 1
            self.update_pixel_position()

    def update_pixel_position(self):
        """
        
        """
        total_grid_size_x = GRID_COLUMN_COUNT * GRID_SQUARE_SIZE + (GRID_COLUMN_COUNT - 1) * GRID_SQUARE_SPACING
        total_grid_size_y = GRID_ROW_COUNT * GRID_SQUARE_SIZE + (GRID_ROW_COUNT - 1) * GRID_SQUARE_SPACING
        start_x = (SCREEN_WIDTH - total_grid_size_x) // 2
        start_y = (SCREEN_HEIGHT - total_grid_size_y) // 2
        self.rect.x = start_x + int(self.grid_pos.x) * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)
        self.rect.y = start_y + int(self.grid_pos.y) * (GRID_SQUARE_SIZE + GRID_SQUARE_SPACING)

    def render(self, surface):
        """
        
        """
        surface.blit(self.image, self.rect)
