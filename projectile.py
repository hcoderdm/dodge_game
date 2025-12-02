# projectile.py

import math
import pygame
import random

from _helpers import *
from _config import (
    PROJECTILE_COLOR,
    PROJECTILE_DRAG,
    PROJECTILE_RADIUS,
    PROJECTILE_RECT_BODY,
    PROJECTILE_RECT_IMAGE,
    PROJECTILE_RECT_SURFACE,
    PROJECTILE_RESTITUTION,
    PROJECTILE_SPEED_MIN,
    PROJECTILE_SPEED_MAX,
    SCREEN_INIT_RECT
)
from _globals import globals


class Projectile(pygame.sprite.Sprite):
    rock_image = None
    _initialized = False

    @classmethod
    def _setup(cls):
        """
        
        """
        # Lazy-load pillar image once after pygame.init()
        surface = pygame.Surface(PROJECTILE_RECT_SURFACE.size, pygame.SRCALPHA)
        try:
            image = pygame.image.load("assets/rock.png").convert_alpha()
            image = pygame.transform.scale(image, PROJECTILE_RECT_IMAGE.size)
        except:
            image = pygame.Surface(PROJECTILE_RECT_IMAGE.size)
            image.fill("#FF00FF")
            pygame.draw.circle(image, PROJECTILE_COLOR, (PROJECTILE_RADIUS, PROJECTILE_RADIUS), PROJECTILE_RADIUS)
        surface.blit(image, PROJECTILE_RECT_IMAGE.topleft)
        cls.rock_image = surface

    def __init__(self):
        """
        Initialize projectile with private methods for position, velocity, and acceleration.
        """
        if not Projectile._initialized:
            Projectile._setup()
            Projectile._initialized = True

        super().__init__()

        self.image = Projectile.rock_image

        self.position = self._initial_position()
        self.velocity = self._initial_velocity()
        self.acceleration = self._initial_acceleration()

        self.angle = 0

        self.rect = self.image.get_rect()
        self.rect.center = self.position

    def _initial_position(self):
        """Private method to determine initial position vector."""
        match random.choice(["top", "right", "bottom", "left"]):
            case "top":
                return pygame.Vector2(random.randint(0, globals.screen_rect.width), 0)
            case "right":
                return pygame.Vector2(globals.screen_rect.width, random.randint(0, globals.screen_rect.height))
            case "bottom":
                return pygame.Vector2(random.randint(0, globals.screen_rect.width), globals.screen_rect.height)
            case "left":
                return pygame.Vector2(0, random.randint(0, globals.screen_rect.height))
    
    def _initial_velocity(self):
        """Private method to determine initial velocity vector."""
        return pygame.Vector2(1, 0).rotate_rad(random.uniform(0, 2 * math.pi))

    def _initial_acceleration(self):
        """Private method to determine initial acceleration vector."""
        return pygame.Vector2(0, 0)

    def update(self, events, target=None):
        """
        Update projectile position, velocity, and acceleration.
        Implements drag and bounce acceleration. On bounce, projectiles aim toward the target.
        Args:
            events: pygame events
            target: (x, y) tuple to aim at after bounce
        """
        # Apply drag (reduce velocity)
        self.velocity *= PROJECTILE_DRAG

        # Clamp speed to min/max
        speed = self.velocity.length()
        if speed < PROJECTILE_SPEED_MIN:
            self.velocity.scale_to_length(PROJECTILE_SPEED_MIN)
        elif speed > PROJECTILE_SPEED_MAX:
            self.velocity.scale_to_length(PROJECTILE_SPEED_MAX)

        # Update position
        self.position += self.velocity

        bounced = False
        # Bounce off left/right
        if self.position.x - PROJECTILE_RADIUS < 0:
            self.position.x = PROJECTILE_RADIUS
            self.velocity.x *= -1
            bounced = True
        elif self.position.x + PROJECTILE_RADIUS > globals.screen_rect.width:
            self.position.x = globals.screen_rect.width - PROJECTILE_RADIUS
            self.velocity.x *= -1
            bounced = True

        # Bounce off top/bottom
        if self.position.y - PROJECTILE_RADIUS < 0:
            self.position.y = PROJECTILE_RADIUS
            self.velocity.y *= -1
            bounced = True
        elif self.position.y + PROJECTILE_RADIUS > globals.screen_rect.height:
            self.position.y = globals.screen_rect.height - PROJECTILE_RADIUS
            self.velocity.y *= -1
            bounced = True

        # Accelerate on bounce: aim toward target
        if bounced and target is not None:
            direction = pygame.Vector2(target) - self.position
            if direction.length() > 0:
                direction = direction.normalize()
            restitution_factor = random.gauss(PROJECTILE_RESTITUTION, PROJECTILE_RESTITUTION * 0.2)
            self.acceleration = direction * restitution_factor
        
        elif bounced:
            restitution_factor = random.gauss(PROJECTILE_RESTITUTION, PROJECTILE_RESTITUTION * 0.2)
            self.acceleration = self.velocity.normalize() * restitution_factor
        
        else:
            self.acceleration = pygame.Vector2(0, 0)

        # Apply acceleration
        self.velocity += self.acceleration

        # Clamp again after acceleration
        speed = self.velocity.length()
        if speed < PROJECTILE_SPEED_MIN:
            self.velocity.scale_to_length(PROJECTILE_SPEED_MIN)
        elif speed > PROJECTILE_SPEED_MAX:
            self.velocity.scale_to_length(PROJECTILE_SPEED_MAX)

        # Round values to prevent floating point errors
        self.position.xy = tuple(round(i, 4) for i in self.position.xy)
        self.velocity.xy = tuple(round(i, 4) for i in self.velocity.xy)
        self.acceleration.xy = tuple(round(i, 4) for i in self.acceleration.xy)

        # Spin logic: update angle and rotated image
        self.angle += 5 * speed / PROJECTILE_RADIUS
        rotated_image = pygame.transform.rotate(Projectile.rock_image, self.angle)
        self.image = rotated_image

        self.rect.center = self.position