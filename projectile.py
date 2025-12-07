# projectile.py

import math
import pygame
import random

from player import Player

from _config import (
    ASSET_SCALE,
    PROJECTILE_DRAG,
    PROJECTILE_RECT_IMAGE,
    PROJECTILE_RECT_SURFACE,
    PROJECTILE_RESTITUTION,
    PROJECTILE_SPEED_MAX,
    PROJECTILE_SPEED_MIN
)
from _globals import globals


class Projectile(pygame.sprite.Sprite):
    """
    
    """
    rock_image = None
    _initialized = False

    @classmethod
    def _setup(cls):
        """
        Initialize the static rock_image for all Projectile instances.
        Loads and scales the projectile image, or creates a fallback if loading fails.
        """
        surface = pygame.Surface(PROJECTILE_RECT_SURFACE.size, pygame.SRCALPHA)
        try:
            image = pygame.image.load("assets/rock.png").convert_alpha()
            image = pygame.transform.scale_by(image, ASSET_SCALE)
        except Exception:
            # Fallback: magenta box if image load fails
            image = pygame.Surface(PROJECTILE_RECT_IMAGE.size)
            image.fill("#FF00FF")
        surface.blit(image, PROJECTILE_RECT_IMAGE.topleft)

        cls.rock_image = surface

    def __init__(self, target: Player):
        """
        Initialize a Projectile instance with position, velocity, and acceleration.
        The projectile will target the given Player.

        :param target: The Player instance to target.
        :type target: Player
        """
        super().__init__()

        if not Projectile._initialized:
            Projectile._setup()
            Projectile._initialized = True

        self.target = target

        self.image = Projectile.rock_image
        self.position = pygame.Vector2(0, 0)
        self.velocity = pygame.Vector2(0, 0)
        self.acceleration = pygame.Vector2(0, 0)
        self.angle = 0
        self.rect = self.image.get_rect()
        self.radius = (self.rect.width + self.rect.height) / 4

        # Initialize (reset) dynamic state
        self.reset()

    def reset(self):
        """
        Reset the projectile's dynamic state to a random edge position, random velocity,
        and zero acceleration. Angle is reset. Updates the rect to match position.
        """
        # Randomly choose a spawn edge and position
        side = random.choice(["top", "right", "bottom", "left"])
        if side == "top":
            pos = pygame.Vector2(random.randint(0, globals.screen_rect.width), 0)
        elif side == "right":
            pos = pygame.Vector2(globals.screen_rect.width, random.randint(0, globals.screen_rect.height))
        elif side == "bottom":
            pos = pygame.Vector2(random.randint(0, globals.screen_rect.width), globals.screen_rect.height)
        elif side == "left":
            pos = pygame.Vector2(0, random.randint(0, globals.screen_rect.height))
        self.position = pos

        # Set a random velocity direction
        self.velocity.xy = pygame.Vector2(1, 0).rotate_rad(random.uniform(0, 2 * math.pi)).xy
        self.acceleration.xy = (0, 0)
        self.angle = 0

        # Update rect to match new position
        self.rect.center = self.position

    def update(self, events: list[pygame.Event]):
        """
        Update the projectile's position, velocity, and acceleration.
        Applies drag, clamps speed, handles wall bounces, and spins the image.
        On bounce, accelerates toward the target if available.

        :param events: List of pygame events.
        :type events: list[pygame.Event]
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

        # Boolean to check for bounces
        bounced = False

        # Handle bounce off left/right walls
        if self.position.x - self.radius < 0:
            self.position.x = self.radius
            self.velocity.x *= -1
            bounced = True
        elif self.position.x + self.radius > globals.screen_rect.width:
            self.position.x = globals.screen_rect.width - self.radius
            self.velocity.x *= -1
            bounced = True

        # Handle bounce off top/bottom walls
        if self.position.y - self.radius < 0:
            self.position.y = self.radius
            self.velocity.y *= -1
            bounced = True
        elif self.position.y + self.radius > globals.screen_rect.height:
            self.position.y = globals.screen_rect.height - self.radius
            self.velocity.y *= -1
            bounced = True

        # Accelerate on bounce: aim toward target if available
        if bounced and self.target is not None:
            direction = pygame.Vector2(self.target.rect.center) - self.position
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
        self.angle += 2 * speed / self.radius
        rotated_image = pygame.transform.rotate(Projectile.rock_image, self.angle)
        rotated_image.set_alpha(self.image.get_alpha())
        self.image = rotated_image

        self.rect.center = self.position