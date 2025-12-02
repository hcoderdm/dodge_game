# globals.py
"""
Dynamic global state for the game. Import and use `globals` anywhere.
"""

import pygame
from time import time

from _config import (
    SCREEN_INIT_RECT
)

class GlobalState:
    def __init__(self):
        self.debug_mode = False
        self.screen_rect = pygame.rect.Rect(SCREEN_INIT_RECT)
        self.round_stats = {
            "human": {
                "start": None,
                "times": []
            },
            "model": {
                "start": None,
                "times": []
            },
        }

# Shared instance
globals = GlobalState()
