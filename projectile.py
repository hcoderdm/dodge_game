# projectile.py
import pygame
import random
from config import PROJECTILE_RADIUS, PROJECTILE_COLOR, PROJECTILE_SPEED, SCREEN_WIDTH, SCREEN_HEIGHT

class Projectile(pygame.sprite.Sprite):
    """
    Projectile entity for the game.
    A circle that moves with a random velocity and bounces off screen edges.
    """
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((PROJECTILE_RADIUS * 2, PROJECTILE_RADIUS * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, PROJECTILE_COLOR, (PROJECTILE_RADIUS, PROJECTILE_RADIUS), PROJECTILE_RADIUS)
        self.pos = pygame.Vector2(
            random.randint(PROJECTILE_RADIUS, SCREEN_WIDTH - PROJECTILE_RADIUS),
            random.randint(PROJECTILE_RADIUS, SCREEN_HEIGHT - PROJECTILE_RADIUS)
        )
        self.rect = self.image.get_rect()
        self.rect.center = self.pos
        angle = random.uniform(0, 2 * 3.141592653589793)
        self.velocity = pygame.Vector2(PROJECTILE_SPEED, 0).rotate_rad(angle)

    def update(self, events):
        self.pos += self.velocity
        # Bounce off left/right
        if self.pos.x - PROJECTILE_RADIUS < 0:
            self.pos.x = PROJECTILE_RADIUS
            self.velocity.x *= -1
        elif self.pos.x + PROJECTILE_RADIUS > SCREEN_WIDTH:
            self.pos.x = SCREEN_WIDTH - PROJECTILE_RADIUS
            self.velocity.x *= -1
        # Bounce off top/bottom
        if self.pos.y - PROJECTILE_RADIUS < 0:
            self.pos.y = PROJECTILE_RADIUS
            self.velocity.y *= -1
        elif self.pos.y + PROJECTILE_RADIUS > SCREEN_HEIGHT:
            self.pos.y = SCREEN_HEIGHT - PROJECTILE_RADIUS
            self.velocity.y *= -1
        self.rect.center = self.pos

    def render(self, surface):
        surface.blit(self.image, self.rect)
